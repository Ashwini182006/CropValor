"""Shared chart renderer."""

import streamlit as st


def render_chart(figure, **kwargs):
    st.plotly_chart(figure, **kwargs)
