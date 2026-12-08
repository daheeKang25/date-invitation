"""Persist invitations. Supabase for cloud; SQLite for local preview.

No administrative credentials are ever sent to the browser.
"""

from __future__ import annotations

from dataclasses import dataclass
from contextlib import closing
from pathlib import Path
import sqlite3
from typing import Any, Mapping
from urllib.parse import urlparse

import requests


PROJECT_ROOT = Path(__file__).resolve().parents[1]
LOCAL_DB = PROJECT_ROOT / "local_data" / "date_invitations.sqlite3"


@dataclass(frozen=True)
class SaveResult:
    success: bool
    backend: str
    message: str


def backend_name(settings: Mapping[str, str]) -> str:
    if settings.get("SUPABASE_URL") and settings.get("SUPABASE_SECRET_KEY"):
        return "supabase"
    return "sqlite"


def _validate_supabase_url(url: str) -> str:
    parsed = urlparse(url.strip())
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("SUPABASE_URL은 https://프로젝트주소 형식이어야 합니다.")
    if not parsed.hostname.endswith(".supabase.co"):
        raise ValueError("SUPABASE_URL에 Supabase 프로젝트 URL을 입력해주세요.")
    return url.rstrip("/")


def save_invitation(data: dict[str, Any], settings: Mapping[str, str]) -> SaveResult:
    required = {"id", "date", "time", "course", "message", "created_at"}
    if not required.issubset(data):
        return SaveResult(False, "error", "저장 데이터에 필수 항목이 없습니다.")

    if backend_name(settings) == "supabase":
        try:
            base_url = _validate_supabase_url(str(settings["SUPABASE_URL"]))
            key = str(settings["SUPABASE_SECRET_KEY"])
            response = requests.post(
                f"{base_url}/rest/v1/date_invitations?on_conflict=id",
                headers={
                    "apikey": key,
                    "Content-Type": "application/json",
                    "Prefer": "resolution=ignore-duplicates,return=minimal",
                },
                json=data,
                timeout=12,
            )
            if not response.ok:
                    print("Supabase HTTP 상태:", response.status_code)
                    print("Supabase 오류 응답:", response.text)
                
            response.raise_for_status()
            return SaveResult(True, "supabase", "Supabase에 영구 저장했습니다.")
        except requests.HTTPError as exc:
            response = exc.response
            status_code = response.status_code if response is not None else "unknown"

            if response is not None:
                print(f"[Supabase HTTP {status_code}] {response.text}")
            
            return SaveResult(
                False,
                "supabase",
                f"Supabase 저장 실패 (HTTP {status_code}). "
                "Streamlit Cloud 로그를 확인해주세요."
            )

        except (requests.RequestException, ValueError) as exc:
            print(f"[Supabase Error] {type(exc).__name__}: {exc}")
            return SaveResult(
                False,
                "supabase",
                "Supabase 연결 오류가 발생했습니다."
            )


    try:
        LOCAL_DB.parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(LOCAL_DB, timeout=10)) as conn, conn:
            conn.execute(
                """CREATE TABLE IF NOT EXISTS date_invitations (
                    id TEXT PRIMARY KEY,
                    date TEXT NOT NULL,
                    time TEXT NOT NULL,
                    course TEXT NOT NULL,
                    message TEXT NOT NULL DEFAULT '',
                    created_at TEXT NOT NULL
                )"""
            )
            conn.execute(
                """INSERT OR IGNORE INTO date_invitations
                (id, date, time, course, message, created_at)
                VALUES (:id, :date, :time, :course, :message, :created_at)""",
                data,
            )
        return SaveResult(True, "sqlite", "로컬 SQLite 파일에 저장했습니다.")
    except sqlite3.Error:
        return SaveResult(False, "sqlite", "로컬 데이터베이스 저장에 실패했습니다.")
