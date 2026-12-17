"""Shared prediction and recommendation content renderer."""

import streamlit as st


def render_result(markdown, **kwargs):
    st.markdown(markdown, **kwargs)


def render_prediction(prediction, **kwargs):
    st.markdown(prediction, **kwargs)
