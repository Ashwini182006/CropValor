"""Shared error state component."""

import streamlit as st


def show_error(message, caption=None):
    st.error(message)
    if caption is not None:
        st.caption(caption)
