"""Shared no-data state component."""

import streamlit as st


def render_empty_state(message, button_label, key=None):
    st.info(message)
    return st.button(button_label, key=key)
