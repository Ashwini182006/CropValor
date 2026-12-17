"""Shared navigation and user menu."""

import streamlit as st

from utils.session import clear_auth_session
from branding import ICON_DATA_URI


def render_sidebar(user=None):
    is_authenticated = isinstance(user, dict)
    is_admin = (
        is_authenticated
        and str(user.get("role", "")).strip().lower() == "admin"
    )
    st.markdown(
        """
        <style>
        [data-testid="stSidebarNav"] {
            display: none !important;
        }
        [data-testid="stSidebar"],
        [data-testid="stSidebar"] > div:first-child {
            background: #14532D !important;
        }
        [data-testid="stSidebar"] * {
            color: #F1F7F3;
        }
        [data-testid="stSidebar"] hr {
            border-color: rgba(255, 255, 255, 0.18) !important;
        }
        [data-testid="stSidebar"] [data-testid="stPageLink"] {
            border-radius: 8px;
            margin: 3px 0;
        }
        [data-testid="stSidebar"] [data-testid="stPageLink"]:hover {
            background: #14532D !important;
        }
        [data-testid="stSidebar"] .stButton > button {
            width: 100%;
            min-height: 42px;
            border-radius: 9px !important;
            background: #14532D !important;
            border: 1px solid #14532D !important;
            color: #FFFFFF !important;
            font-weight: 650 !important;
        }
        [data-testid="stSidebar"] .stButton > button:hover {
            background: #14532D !important;
            border-color: #14532D !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    with st.sidebar:
        st.markdown(
            f"""
            <div style="padding:8px 0 14px">
                <div style="display:flex;align-items:center;gap:9px">
                    <img src="{ICON_DATA_URI}" alt="CropValor" width="42" height="42">
                    <div style="font-size:21px;font-weight:800;letter-spacing:-.4px">
                    CropValor
                    </div>
                </div>
                <div style="font-size:11px;opacity:.8;margin-top:5px">
                    AI-Powered Agricultural Residue Valorization
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.divider()

        pages = [
            ("Home.py", "Home"),
            ("pages/1_Dashboard.py", "Dashboard"),
            ("pages/2_New_Analysis.py", "New Analysis"),
            ("pages/3_History.py", "History"),
            ("pages/4_Analysis_Results.py", "Analysis Result"),
            ("pages/5_Report.py", "Reports"),
            ("pages/6_Profile.py", "My Profile"),
        ]
        if is_admin:
            pages.append(("pages/9_Admin.py", "Admin"))

        for page, label in pages:
            st.page_link(page, label=label)

        st.divider()

        if is_authenticated:
            display_name = user.get("name") or user.get("email") or "User"
            st.markdown(f"**{display_name}**")
            st.caption("Administrator" if is_admin else "User")

            if st.button("Log out", key="global_logout", width="stretch"):
                clear_auth_session(st.session_state)
                st.switch_page("Home.py")
        else:
            st.page_link("pages/8_Login.py", label="Login")
            st.page_link("pages/7_Signup.py", label="Signup")
