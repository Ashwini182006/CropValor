import os
import requests
import streamlit as st

from branding import LOGO_DATA_URI, PAGE_ICON

from responsive_layout import apply_responsive_layout
from components.header import render_page_header
from components.form_fields import text_input
from components.loading_state import spinner
from config import API_BASE_URL as API_URL
from services.auth_service import login, signup
from utils.validators import validate_signup

st.set_page_config(
    page_title="Signup | CropValor",
    page_icon=PAGE_ICON,
    layout="wide",
    initial_sidebar_state="collapsed"
)

apply_responsive_layout()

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
#MainMenu, header, footer {
    display: none !important;
}

.block-container {
    max-width: 100% !important;
    padding: 28px 18px 20px !important;
}

div[data-testid="stVerticalBlockBorderWrapper"] {
    background: #ffffff;
    border: 1px solid #e1ebe3;
    border-radius: 22px;
    box-shadow: 0 18px 55px rgba(24, 74, 48, 0.11);
    padding: 30px 30px 24px;
}

.brand {
    text-align: center;
    color: #205a3d;
    font-size: 16px;
    font-weight: 800;
    letter-spacing: 0.5px;
    margin-bottom: 24px;
}

.brand img {
    display: block;
    width: min(100%, 320px);
    height: auto;
    margin: 0 auto;
}

.brand-icon {
    font-size: 28px;
    margin-bottom: 5px;
}

.auth-title {
    text-align: center;
    color: #14532D;
    font-size: 29px;
    font-weight: 800;
    margin-bottom: 7px;
}

.auth-subtitle {
    text-align: center;
    color: #758278;
    font-size: 13px;
    margin-bottom: 24px;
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
}

.stFormSubmitButton button {
    width: 100%;
}

.st-key-login_navigation button {
    width: auto !important;
    min-width: 112px;
    padding-right: 20px;
    padding-left: 20px;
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
    margin-top: 22px;
    letter-spacing: 0.4px;
}

@media (max-width: 600px) {
    div[data-testid="stVerticalBlockBorderWrapper"] {
        padding: 24px 18px;
    }

    .auth-title {
        font-size: 25px;
    }
}
</style>
""", unsafe_allow_html=True)


# If the user is already logged in, open the dashboard.
if (
    st.session_state.get("logged_in")
    and st.session_state.get("access_token")
):
    st.switch_page("Home.py")


# Center the signup form.
render_page_header(
    "Create Account",
    "Create your account to get started.",
)

left_space, center_column, right_space = st.columns([1, 1.15, 1])

with center_column:
    with st.container(border=True):

        st.markdown(
            f'<div class="brand"><img src="{LOGO_DATA_URI}" alt="CropValor"></div>',
            unsafe_allow_html=True
        )

        with st.form("signup_form"):
            name = text_input(
                "Full Name",
                placeholder="Enter your full name"
            )

            email = text_input(
                "Email Address",
                placeholder="Enter your email"
            )

            password = text_input(
                "Password",
                placeholder="Create a password",
                type="password"
            )

            confirm_password = text_input(
                "Confirm Password",
                placeholder="Re-enter your password",
                type="password"
            )

            submitted = st.form_submit_button(
                "Create Account",
                width="stretch",
            )

        if submitted:
            name = name.strip()
            email = email.strip()
            validation_error = validate_signup(
                name,
                email,
                password,
                confirm_password,
            )

            if validation_error == "required":
                st.warning("Please fill in all fields.")

            elif validation_error == "password_mismatch":
                st.error("Passwords do not match.")

            elif validation_error == "password_short":
                st.warning("Password must contain at least 8 characters.")

            else:
                try:
                    # STEP 1: Register the new user.
                    signup_response = signup(
                        f"{API_URL}/api/auth/signup",
                        json={
                            "name": name,
                            "email": email,
                            "password": password
                        },
                        timeout=20
                    )

                    if signup_response.status_code in (200, 201):
                        # STEP 2: Automatically log in after signup.
                        with spinner("Account created. Logging you in..."):
                            login_response = login(
                                f"{API_URL}/api/auth/login",
                                json={
                                    "email": email,
                                    "password": password
                                },
                                timeout=20
                            )

                        if login_response.ok:
                            data = login_response.json()
                            token = data.get("access_token")
                            user = data.get("user", {})

                            if not token:
                                st.error(
                                    "Account created, but the login response "
                                    "did not contain an access token. "
                                    "Please log in manually."
                                )

                            else:
                                # STEP 3: Save the same session values
                                # used by the existing Login page.
                                st.session_state["logged_in"] = True
                                st.session_state["user"] = user
                                st.session_state["access_token"] = token

                                st.success(
                                    "Account created and login successful!"
                                )

                                # Continue to the requested page or home.
                                destination = st.session_state.pop(
                                    "auth_redirect_page",
                                    "Home.py",
                                )
                                if destination not in {
                                    "Home.py",
                                    "pages/1_Dashboard.py",
                                    "pages/2_New_Analysis.py",
                                    "pages/3_History.py",
                                    "pages/4_Analysis_Results.py",
                                    "pages/5_Report.py",
                                    "pages/6_Profile.py",
                                }:
                                    destination = "Home.py"
                                st.switch_page(destination)

                        else:
                            try:
                                detail = login_response.json().get(
                                    "detail",
                                    "Automatic login failed."
                                )
                            except ValueError:
                                detail = "Automatic login failed."

                            st.warning(
                                "Your account was created successfully, "
                                f"but automatic login failed: {detail}"
                            )
                            st.info(
                                "Please go to the Login page and sign in."
                            )

                    else:
                        try:
                            detail = signup_response.json().get(
                                "detail",
                                "Unable to create your account."
                            )
                        except ValueError:
                            detail = "Unable to create your account."

                        st.error(f"Signup failed: {detail}")

                except requests.exceptions.ConnectionError:
                    st.error(
                        "Backend is not running. Start your FastAPI server "
                        "and try again."
                    )

                except requests.exceptions.Timeout:
                    st.error(
                        "The server took too long to respond. Please try again."
                    )

                except requests.exceptions.RequestException as error:
                    st.error(f"Request failed: {error}")

        st.markdown(
            '<div class="auth-footer">'
            'CropValor · SMARTER AGRICULTURE · GREENER FUTURE'
            '</div>',
            unsafe_allow_html=True
        )

    st.markdown(
        "Already have an account? Log in below."
    )

    if st.button(
        "Go to Login",
        type="primary",
        width="content",
        key="login_navigation",
    ):
        st.switch_page("pages/8_Login.py")
