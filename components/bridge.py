"""Small zero-build Streamlit component wrappers."""
from functools import lru_cache
from pathlib import Path

import streamlit.components.v1 as components


@lru_cache(maxsize=None)
def _component(name: str):
    path = Path(__file__).resolve().parent / name
    return components.declare_component(f"lovely_{name}", path=str(path))


def envelope_card(**kwargs):
    return _component("envelope")(**kwargs)


def message_card(**kwargs):
    return _component("message")(**kwargs)


def proposal_card(**kwargs):
    return _component("proposal")(**kwargs)
