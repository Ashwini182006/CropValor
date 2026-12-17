import requests
import os
import streamlit as st

from branding import LOGO_DATA_URI, PAGE_ICON
from responsive_layout import apply_responsive_layout
from components.header import render_page_header
from components.form_fields import text_input
from config import API_BASE_URL as API_URL
from services.auth_service import get_current_user, login
from utils.validators import has_login_credentials

# ============================================================
# CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Login | CropValor",
    page_icon=PAGE_ICON,
    layout="wide",
    initial_sidebar_state="collapsed"
)

apply_responsive_layout()

auth_notice = st.session_state.pop("auth_notice", None)

# ============================================================
# STYLING
# ============================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"], [data-testid="stAppViewContainer"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: linear-gradient(135deg, #f1f7f2 0%, #f8faf8 55%, #e8f2eb 100%);
}

[data-testid="stHeader"],
[data-testid="stToolbar"],
[data-testid="stSidebar"],
[data-testid="stSidebarNav"],
[data-testid="collapsedControl"],
[data-testid="stDecoration"],
[data-testid="stStatusWidget"],
#MainMenu,
header,
footer {
    display: none !important;
    visibility: hidden !important;
}

.block-container {
    max-width: 100% !important;
    padding: 28px 18px 20px !important;
}

.brand {
    text-align: center;
    color: #205a3d;
    font-size: 16px;
    font-weight: 800;
    letter-spacing: 0.5px;
    margin-bottom: 25px;
}

.brand img {
    display: block;
    width: min(100%, 320px);
    height: auto;
    margin: 0 auto;
}

.brand-icon {
    display: inline-block;
    font-size: 26px;
    margin-bottom: 5px;
}

.auth-title {
    text-align: center;
    color: #14532D;
    font-size: 30px;
    font-weight: 800;
    margin-bottom: 7px;
}

.auth-subtitle {
    text-align: center;
    color: #758278;
    font-size: 13px;
    margin-bottom: 25px;
}

.stTextInput label {
    color: #344c3c !important;
    font-weight: 600 !important;
    font-size: 13px !important;
}

.stTextInput input {
    min-height: 45px;
    border: 1px solid #d7e2da;
    border-radius: 9px;
    background: #fbfdfb;
}

.stTextInput input:focus {
    border-color: #39845b;
    box-shadow: 0 0 0 2px rgba(57, 132, 91, 0.12);
}

.stFormSubmitButton button,
.stButton button {
    min-height: 45px;
    border-radius: 9px;
    border: none;
    background: #14532D;
    color: #ffffff;
    font-weight: 700;
    transition: 0.2s ease;
}

.stFormSubmitButton button {
    width: 100%;
}

.st-key-login_signup_navigation button {
    width: auto !important;
    min-width: 56px;
    padding-right: 16px;
    padding-left: 16px;
}

.stFormSubmitButton button:hover,
.stButton button:hover {
    background: #14532D;
    color: #ffffff;
    border: none;
}

.auth-footer {
    text-align: center;
    color: #7b877e;
    font-size: 11px;
    margin-top: 24px;
    letter-spacing: 0.5px;
}

div[data-testid="stAlert"] {
    border-radius: 10px;
    text-align: center;
}

@media (max-width: 600px) {
    .auth-title {
        font-size: 26px;
    }
}
</style>
""", unsafe_allow_html=True)

# ============================================================
# LOGIN FORM
# ============================================================

render_page_header(
    "Welcome Back",
    "Sign in to continue to your account.",
)

left_space, center_column, right_space = st.columns([1, 1.15, 1])

with center_column:
    if auth_notice:
        st.info(auth_notice)

    st.markdown(
        f'<div class="brand"><img src="{LOGO_DATA_URI}" alt="CropValor"></div>',
        unsafe_allow_html=True
    )

    with st.form("login_form", border=False):
        email = text_input(
            "Email Address",
            placeholder="Enter your email"
        )

        password = text_input(
            "Password",
            placeholder="Enter your password",
            type="password"
        )

        submitted = st.form_submit_button("Login", width="stretch")

    # --------------------------------------------------------
    # HANDLE LOGIN
    # --------------------------------------------------------

    if submitted:
        if not has_login_credentials(email, password):
            st.warning("Please enter both your email and password.")

        else:
            try:
                response = login(
                    f"{API_URL}/api/auth/login",
                    json={
                        "email": email.strip(),
                        "password": password
                    },
                    timeout=15
                )

                if response.ok:
                    result = response.json()

                    access_token = result.get("access_token")
                    user = result.get("user")

                    if (
                        not access_token
                        or not isinstance(user, dict)
                        or user.get("id") is None
                    ):
                        st.error(
                            "Login response is missing required user "
                            "or authentication details."
                        )

                    else:
                        # Fetch the authoritative user and role
                        # from the authenticated backend endpoint.
                        headers = {
                            "Authorization": f"Bearer {access_token}"
                        }

                        me_response = get_current_user(
                            f"{API_URL}/api/auth/me",
                            headers=headers,
                            timeout=15
                        )

                        if not me_response.ok:
                            st.error(
                                "Unable to verify your account. "
                                "Please try logging in again."
                            )

                        else:
                            me_data = me_response.json()
                            verified_user = me_data.get("user")

                            if not isinstance(verified_user, dict):
                                st.error(
                                    "The backend returned invalid "
                                    "user verification data."
                                )

                            elif str(verified_user.get("id")) != str(user["id"]):
                                st.error(
                                    "User verification failed. Please try again."
                                )

                            else:
                                # Clear stale authentication and analysis state.
                                for key in (
                                    "access_token",
                                    "token",
                                    "auth_token",
                                    "user",
                                    "logged_in",
                                    "analysis_id",
                                    "analysis_response",
                                    "analysis_result",
                                ):
                                    st.session_state.pop(key, None)

                                # Store verified backend user and token.
                                st.session_state["access_token"] = access_token
                                st.session_state["user"] = verified_user
                                st.session_state["logged_in"] = True

                                st.success("Login successful!")

                                # Admin role is assigned by backend
                                # according to ADMIN_USER_ID.
                                if verified_user.get("role") == "admin":
                                    st.switch_page("pages/9_Admin.py")
                                else:
                                    destination = st.session_state.pop(
                                        "auth_redirect_page",
                                        "pages/1_Dashboard.py",
                                    )
                                    allowed_destinations = {
                                        "Home.py",
                                        "pages/1_Dashboard.py",
                                        "pages/2_New_Analysis.py",
                                        "pages/3_History.py",
                                        "pages/4_Analysis_Results.py",
                                        "pages/5_Report.py",
                                        "pages/6_Profile.py",
                                    }
                                    if destination not in allowed_destinations:
                                        destination = "pages/1_Dashboard.py"
                                    st.switch_page(destination)

                else:
                    try:
                        detail = response.json().get(
                            "detail",
                            "Please check your credentials."
                        )
                    except (ValueError, AttributeError):
                        detail = "Please check your credentials."

                    normalized_detail = str(detail).strip().lower()
                    account_missing = any(
                        message in normalized_detail
                        for message in (
                            "user not found",
                            "account not found",
                            "email not found",
                            "not registered",
                            "no account exists",
                            "user does not exist",
                            "account does not exist",
                        )
                    )

                    if account_missing:
                        st.info(
                            "No account was found for this email. "
                            "Taking you to sign up."
                        )
                        st.switch_page("pages/7_Signup.py")
                    else:
                        st.error(f"Login failed: {detail}")

            except requests.exceptions.ConnectionError:
                st.error(
                    "Backend is not running. Please start your FastAPI server."
                )

            except requests.exceptions.Timeout:
                st.error(
                    "The server took too long to respond. Please try again."
                )

            except requests.exceptions.RequestException:
                st.error(
                    "Unable to connect to the server. Please try again."
                )

            except ValueError:
                st.error(
                    "The server returned an invalid response. "
                    "Please check your backend."
                )

    st.markdown(
        '<div class="auth-footer">CropValor · SMARTER AGRICULTURE · GREENER FUTURE</div>',
        unsafe_allow_html=True
    )

    st.markdown("Don't have an account?")
    if st.button(
        "Sign up",
        type="primary",
        width="content",
        key="login_signup_navigation",
    ):
        st.switch_page("pages/7_Signup.py")
