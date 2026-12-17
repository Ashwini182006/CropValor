import streamlit as st
from components.sidebar import render_sidebar
from utils.session import clear_auth_session, get_access_token


# ============================================================
# AUTH GUARD - CropValor
# Protects all pages that require login
# ============================================================

def require_login(page_path):
    """
    Protects Streamlit pages using the login session.
    Keeps user and access token synchronized.
    Provides a common logout action in the sidebar.
    """

    # --------------------------------------------------------
    # 1. GET LOGIN SESSION
    # --------------------------------------------------------
    access_token = get_access_token(st.session_state)
    current_user = st.session_state.get("user")

    # Support token aliases if another page uses them.
    if access_token and not st.session_state.get("access_token"):
        st.session_state["access_token"] = access_token

    # --------------------------------------------------------
    # 2. CHECK LOGIN
    # --------------------------------------------------------
    if not access_token or not isinstance(current_user, dict):

        # Clear incomplete or invalid authentication state.
        clear_auth_session(st.session_state)

        page_name = {
            "pages/1_Dashboard.py": "Dashboard",
            "pages/2_New_Analysis.py": "New Analysis",
            "pages/3_History.py": "History",
            "pages/4_Analysis_Results.py": "Analysis Result",
            "pages/5_Report.py": "Reports",
            "pages/6_Profile.py": "Profile",
            "pages/9_Admin.py": "Admin",
        }.get(page_path, "this page")

        st.session_state["auth_redirect_page"] = page_path
        st.session_state["auth_notice"] = (
            f"Please log in first to view the {page_name} page. "
            "If you don't have an account, create one."
        )
        st.switch_page("pages/8_Login.py")
        st.stop()

    # --------------------------------------------------------
    # 3. MARK USER AS LOGGED IN
    # --------------------------------------------------------
    st.session_state["logged_in"] = True
    render_sidebar(current_user)
