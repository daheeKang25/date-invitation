"""Will You Date Me? A mobile-first, Streamlit date-invitation experience.

Run: streamlit run app.py
"""

from __future__ import annotations

from datetime import datetime
from html import escape
import hmac
import os
from pathlib import Path
from uuid import uuid4
from zoneinfo import ZoneInfo

import streamlit as st

from components.bridge import envelope_card, message_card, proposal_card
from config import (
    APP_TITLE,
    COURSE_OPTIONS,
    MESSAGES,
    PASSWORD_HINT,
    PROPOSAL_SUBTITLE,
    PROPOSAL_TITLE,
    SUCCESS_MESSAGE,
    SUCCESS_TITLE,
    TIME_OPTIONS,
    WELCOME_CAPTION,
    WELCOME_TITLE,
)
from utils.database import backend_name, save_invitation


ROOT = Path(__file__).resolve().parent
KST = ZoneInfo("Asia/Seoul")

st.set_page_config(
    page_title=APP_TITLE,
    page_icon="💌",
    layout="centered",
    initial_sidebar_state="collapsed",
)


def get_secret(name: str, default: str = "") -> str:
    """Read Streamlit Secrets / environment variables without requiring secrets.toml."""
    try:
        value = st.secrets.get(name)
        if value is not None:
            return str(value)
    except Exception:
        # Streamlit raises StreamlitSecretNotFoundError when no secrets file exists.
        pass
    return os.environ.get(name, default)


def init_state() -> None:
    values = {
        "stage": 0,
        "authorized": False,
        "selected_course": "카페 데이트",
        "request_id": str(uuid4()),
        "saved_record": None,
        "storage_result": None,
    }
    for key, value in values.items():
        if key not in st.session_state:
            st.session_state[key] = value


def go_to(stage: int) -> None:
    st.session_state.stage = stage
    st.rerun()


def decorate() -> None:
    css = (ROOT / "styles" / "style.css").read_text(encoding="utf-8")
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
    st.markdown(
        '<div class="bg-hearts" aria-hidden="true">'
        "<span>♥</span><span>♡</span><span>♥</span><span>♡</span><span>♥</span>"
        "</div>",
        unsafe_allow_html=True,
    )


def title(eyebrow: str, heading: str, subheading: str = "") -> None:
    st.markdown(
        '<div class="hero-head">'
        f'<div class="hero-eyebrow">{escape(eyebrow)}</div>'
        f'<div class="hero-title">{escape(heading)}</div>'
        f'<p class="hero-subtitle">{escape(subheading)}</p>'
        "</div>",
        unsafe_allow_html=True,
    )


def dots(current: int) -> None:
    # The password gate is outside the invitation's five progress markers.
    if current < 1:
        return
    cells = "".join(
        f'<span class="progress-dot {"active" if n == current else ""}"></span>'
        for n in range(1, 6)
    )
    st.markdown(f'<div class="progress-line" aria-hidden="true">{cells}</div>', unsafe_allow_html=True)


def screen_password() -> None:
    title("JUST FOR YOU", "비밀 초대장이 도착했어요 💌", "초대장을 열려면 비밀번호가 필요해요.")
    st.markdown('<div class="heart-symbol" aria-hidden="true">🔐</div>', unsafe_allow_html=True)
    with st.form("password_gate", clear_on_submit=False):
        entered = st.text_input(
            "비밀번호",
            type="password",
            max_chars=6,
            placeholder="6자리 비밀번호",
            help=PASSWORD_HINT,
            autocomplete="off",
        )
        st.markdown(f'<p class="small-note">{escape(PASSWORD_HINT)}</p>', unsafe_allow_html=True)
        submitted = st.form_submit_button("초대장 열기 ♡", use_container_width=True)
    if submitted:
        # Convenience default: 020907. Set INVITATION_PASSWORD in Secrets
        # before deploying any personal content or sensitive information.
        expected = get_secret("INVITATION_PASSWORD", "020907")
        if hmac.compare_digest(entered.strip(), expected):
            st.session_state.authorized = True
            go_to(1)
        else:
            st.error("앗, 비밀번호가 조금 다른 것 같아! 다시 입력해줘")


def screen_envelope() -> None:
    dots(1)
    title("A LITTLE SURPRISE FOR YOU", WELCOME_TITLE, WELCOME_CAPTION)
    result = envelope_card(key="envelope_v1", default=None)
    if result == "opened":
        go_to(2)


def screen_message() -> None:
    dots(2)
    title("FROM MY HEART", "너에게 하고 싶은 말이 있어 💗", "작은 편지니까 끝까지 읽어줘!")
    result = message_card(lines=MESSAGES, key="message_v1", default=None)
    if result == "done":
        go_to(3)


def screen_proposal() -> None:
    dots(3)
    title("ONE IMPORTANT QUESTION", PROPOSAL_TITLE, PROPOSAL_SUBTITLE)
    result = proposal_card(title=PROPOSAL_TITLE, key="proposal_v1", default=None)
    if result == "accepted":
        go_to(4)


def screen_date_selection() -> None:
    dots(4)
    title("OUR LITTLE PLAN", "우리의 데이트를 골라줘! 💕", "언제, 어디서 만나면 좋을까?")
    settings = {
        "SUPABASE_URL": get_secret("SUPABASE_URL"),
        "SUPABASE_SECRET_KEY": get_secret("SUPABASE_SECRET_KEY"),
    }
    if backend_name(settings) == "sqlite":
        st.info("지금은 로컬 저장 모드예요. Streamlit Cloud에서 영구 저장하려면 Supabase Secrets를 설정해주세요.")

    today = datetime.now(KST).date()
    chosen_date = st.date_input(
        "📅 데이트 날짜",
        value=st.session_state.get("date_choice", today),
        min_value=today,
        key="date_choice",
        format="YYYY-MM-DD",
    )
    chosen_time = st.selectbox(
        "🕒 만나는 시간",
        options=TIME_OPTIONS,
        index=1,
        format_func=lambda value: {
            "12:00": "오후 12시 (12:00)",
            "15:00": "오후 3시 (15:00)",
            "18:00": "오후 6시 (18:00)",
        }.get(value, value),
        key="time_choice",
    )

    st.markdown("**💞 어떤 데이트가 좋아?**")
    cols = st.columns(2, gap="small")
    for idx, (emoji, name, description) in enumerate(COURSE_OPTIONS):
        with cols[idx % 2]:
            selected = st.session_state.selected_course == name
            st.markdown(
                f'<div class="course-preview">{escape(description)}</div>',
                unsafe_allow_html=True,
            )
            if st.button(
                f"{'✓ ' if selected else ''}{emoji} {name}",
                key=f"course_{idx}",
                use_container_width=True,
            ):
                st.session_state.selected_course = name
                st.rerun()
    st.markdown(
        f'<div class="course-active">선택한 코스: {escape(st.session_state.selected_course)} ♡</div>',
        unsafe_allow_html=True,
    )
    message = st.text_area(
        "💬 추가로 하고 싶은 말",
        placeholder="이것도 같이 하고 싶어!",
        max_chars=500,
        key="extra_message",
    )

    if st.button("데이트 확정하기 💗", type="primary", use_container_width=True):
        record = {
            "id": st.session_state.request_id,
            "date": chosen_date.isoformat(),
            "time": chosen_time,
            "course": st.session_state.selected_course,
            "message": message.strip(),
            "created_at": datetime.now(KST).isoformat(),
        }
        with st.spinner("데이트 약속을 저장하는 중... ♡"):
            result = save_invitation(record, settings)
        if result.success:
            st.session_state.saved_record = record
            st.session_state.storage_result = result
            go_to(5)
        else:
            st.error(result.message)
            st.caption("입력한 내용은 그대로 유지되므로 설정을 확인한 뒤 다시 시도할 수 있어요.")


def screen_result() -> None:
    if not st.session_state.saved_record:
        go_to(4)
    record = st.session_state.saved_record
    result = st.session_state.storage_result
    dots(5)
    title("IT'S A DATE!", SUCCESS_TITLE, "우리의 특별한 하루가 정해졌어.")
    st.markdown(
        '<div class="celebration" aria-hidden="true">'
        "<span>💗</span><span>💕</span><span>💖</span><span>♡</span><span>💞</span>"
        "</div>",
        unsafe_allow_html=True,
    )
    info = [
        ("📅", record["date"]),
        ("🕒", record["time"]),
        ("💗", record["course"]),
    ]
    if record["message"]:
        info.append(("💬", record["message"]))
    lines = "".join(
        f'<div class="result-line"><span class="emoji">{emoji}</span><span>{escape(value)}</span></div>'
        for emoji, value in info
    )
    st.markdown(
        f'<div class="result-card"><div class="result-kicker">OUR DATE ♡</div>{lines}</div>',
        unsafe_allow_html=True,
    )
    st.markdown(f'<p class="center-text">{escape(SUCCESS_MESSAGE)}</p>', unsafe_allow_html=True)
    if result.backend == "supabase":
        st.success("💾 데이트 약속이 안전하게 저장되었어요!")
    else:
        st.warning("💾 이 실행 환경의 SQLite 파일에 저장되었어요. Streamlit Cloud에서는 앱 재시작 시 사라질 수 있으니 Supabase를 연결해주세요.")

    invitation_text = (
        "💌 우리의 데이트 초대장 💌\n"
        f"날짜: {record['date']}\n시간: {record['time']}\n"
        f"코스: {record['course']}\n"
        f"추가 요청: {record['message'] or '없음'}\n\n"
        f"{SUCCESS_MESSAGE}\n"
    )
    st.download_button(
        "데이트 초대장 저장하기 ⬇",
        data=invitation_text,
        file_name="our_date.txt",
        mime="text/plain; charset=utf-8",
        use_container_width=True,
    )
    if st.button("처음부터 다시 보기 ↺", use_container_width=True):
        # Reset the widget values, component event keys, and invitation id.
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.rerun()


init_state()
decorate()

# Only the gate is publicly visible; no screen can be reached without login.
if not st.session_state.authorized:
    screen_password()
else:
    screens = {
        1: screen_envelope,
        2: screen_message,
        3: screen_proposal,
        4: screen_date_selection,
        5: screen_result,
    }
    screens.get(st.session_state.stage, screen_envelope)()

st.markdown('<p class="small-note">made with love ♡</p>', unsafe_allow_html=True)
