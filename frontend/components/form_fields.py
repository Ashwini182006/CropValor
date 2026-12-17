"""Shared form field helpers."""

import streamlit as st


def text_input(label, **kwargs):
    return st.text_input(label, **kwargs)


def text_area(label, **kwargs):
    return st.text_area(label, **kwargs)
