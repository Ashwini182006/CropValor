"""Shared confirmation input component."""

import streamlit as st


def confirm_action(label, key, disabled=False):
    return st.checkbox(label, key=key, disabled=disabled)
