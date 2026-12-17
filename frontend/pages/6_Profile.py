from datetime import datetime, timezone

import streamlit as st

from branding import PAGE_ICON

from responsive_layout import apply_responsive_layout
from components.header import render_page_header
from auth_guard import require_login
from config import API_BASE_URL
from services.profile_service import (
    api_request as profile_api_request,
    load_history as fetch_profile_history,
    load_photo as fetch_profile_photo,
    load_profile as fetch_profile,
)
from utils.error_handler import show_api_error
from utils.formatters import format_date, get_value, item_date, safe_html
from utils.session import clear_auth_session


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="My Profile | CropValor",
    page_icon=PAGE_ICON,
    layout="wide",
    initial_sidebar_state="expanded",
)

apply_responsive_layout()

require_login("pages/6_Profile.py")
st.markdown(
    """
    <style>
    [data-testid="stSidebarNav"] {
        display: none !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

PROFILE_URL = f"{API_BASE_URL}/api/auth/me"
DELETE_ACCOUNT_URL = f"{API_BASE_URL}/api/profile"
UPDATE_PROFILE_URL = f"{API_BASE_URL}/api/auth/profile"
PROFILE_PHOTO_URL = f"{API_BASE_URL}/api/auth/profile-photo"
HISTORY_URL = f"{API_BASE_URL}/api/history"
LOGIN_PAGE = "pages/8_Login.py"

MAX_PHOTO_SIZE = 2 * 1024 * 1024

token = st.session_state.get("access_token")
session_user = st.session_state.get("user", {})

if not token:
    st.warning("Please log in to view your profile.")
    st.stop()

HEADERS = {"Authorization": f"Bearer {token}"}


# ============================================================
# HELPERS
# ============================================================

def api_request(method, url, **kwargs):
    return profile_api_request(method, url, HEADERS, **kwargs)


# ============================================================
# LOAD PROFILE AND HISTORY
# ============================================================

profile = fetch_profile(PROFILE_URL, HEADERS, session_user)
history = fetch_profile_history(HISTORY_URL, HEADERS)

name = str(
    get_value(
        profile,
        "full_name",
        "display_name",
        "name",
        default=get_value(
            session_user,
            "full_name",
            "display_name",
            "name",
            default="User",
        ),
    )
).strip() or "User"

email = str(
    get_value(
        profile,
        "email",
        "email_address",
        default=get_value(
            session_user,
            "email",
            "email_address",
            default="",
        ),
    )
).strip()

created_at = get_value(
    profile,
    "created_at",
    "account_created",
    "created",
    default=get_value(
        session_user,
        "created_at",
        "account_created",
        default="",
    ),
)

member_since = format_date(created_at)

if "profile_edit_mode" not in st.session_state:
    st.session_state.profile_edit_mode = False

if "profile_photo_bytes" not in st.session_state:
    st.session_state.profile_photo_bytes = fetch_profile_photo(
        PROFILE_PHOTO_URL,
        HEADERS,
    )

if "show_delete_confirmation" not in st.session_state:
    st.session_state.show_delete_confirmation = False

if "security_verified" not in st.session_state:
    st.session_state.security_verified = False


# ============================================================
# ACTIVITY METRICS
# ============================================================

now = datetime.now(timezone.utc)
month_count = 0
crop_set = set()

for item in history:
    if not isinstance(item, dict):
        continue

    raw_date = item_date(item)

    if raw_date:
        try:
            if isinstance(raw_date, (int, float)):
                parsed = datetime.fromtimestamp(
                    raw_date,
                    tz=timezone.utc,
                )
            else:
                parsed = datetime.fromisoformat(
                    str(raw_date).replace("Z", "+00:00")
                )

                if parsed.tzinfo is None:
                    parsed = parsed.replace(tzinfo=timezone.utc)

            if parsed.year == now.year and parsed.month == now.month:
                month_count += 1

        except (ValueError, TypeError, OverflowError, OSError):
            pass

    crop = get_value(
        item,
        "crop",
        "crop_type",
        "crop_name",
        "residue_type",
        "residue",
        "residue_name",
        default="",
    )

    if crop:
        crop_set.add(str(crop).strip().casefold())


# ============================================================
# CSS
# ============================================================

st.markdown(
    """
    <style>
    @import url(
        'https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap'
    );

    :root {
        --primary: #14532D;
        --primary-dark: #14532D;
        --primary-light: #EAF5EE;
        --border: #E2E8F0;
        --text: #202B36;
        --muted: #667085;
    }

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    .stApp,
    [data-testid="stAppViewContainer"],
    [data-testid="stMain"],
    section.main {
        background: #FFFFFF !important;
    }

    [data-testid="stMainBlockContainer"] {
        max-width: 100% !important;
        width: 100% !important;
        padding: 3.5rem clamp(1rem, 3vw, 2.5rem) 1.5rem !important;
    }

    /* GREEN SIDEBAR */

    [data-testid="stSidebar"] {
        background: #14532D !important;
    }

    [data-testid="stSidebar"] * {
        color: #FFFFFF;
    }

    [data-testid="stSidebar"] a {
        color: #FFFFFF !important;
    }

    [data-testid="stSidebar"] .stButton > button {
        background: #14532D !important;
        color: #FFFFFF !important;
        border: 1px solid #14532D !important;
        border-radius: 8px !important;
        font-weight: 650 !important;
    }

    [data-testid="stSidebar"] .stButton > button:hover {
        background: #14532D !important;
    }

    /* STREAMLIT SPACING */

    [data-testid="stVerticalBlock"] {
        gap: 0.65rem;
        min-width: 0 !important;
    }

    [data-testid="stMainBlockContainer"] hr {
        margin: 0.5rem 0 0.8rem !important;
    }

    [data-testid="stVerticalBlockBorderWrapper"] {
        box-sizing: border-box !important;
        border: 1px solid var(--border) !important;
        border-radius: 13px !important;
        height: auto !important;
        min-width: 0 !important;
        overflow: visible !important;
    }

    [data-testid="stHorizontalBlock"] {
        align-items: stretch !important;
        min-width: 0 !important;
    }

    /* MY PROFILE HEADER */

    .profile-header {
        display: block !important;
        position: relative !important;
        width: 100% !important;
        box-sizing: border-box !important;
        height: auto !important;
        min-height: 112px !important;
        overflow: visible !important;
        padding: 22px 26px !important;
        margin: 10px 0 22px 0 !important;
        background: #FFFFFF !important;
        border: 1px solid #E2E8F0 !important;
        border-left: 5px solid #14532D !important;
        border-radius: 13px !important;
    }

    .profile-heading {
        display: block !important;
        visibility: visible !important;
        opacity: 1 !important;
        position: static !important;
        color: #14532D !important;
        font-size: 32px !important;
        line-height: 1.35 !important;
        font-weight: 800 !important;
        letter-spacing: -0.7px !important;
        margin: 0 0 7px 0 !important;
        padding: 0 !important;
        overflow-wrap: anywhere !important;
    }

    .profile-subheading {
        display: block !important;
        visibility: visible !important;
        opacity: 1 !important;
        position: static !important;
        color: #667085 !important;
        font-size: 13px !important;
        line-height: 1.7 !important;
        margin: 0 !important;
        padding: 0 !important;
        overflow-wrap: anywhere !important;
    }

    .member-badge {
        display: inline-block;
        color: #14532D;
        background: #EAF5EE;
        border: 1px solid #D3E9DB;
        border-radius: 20px;
        padding: 7px 10px;
        font-size: 10px;
        font-weight: 700;
        white-space: nowrap;
    }

    .section-heading {
        color: #14532D;
        font-size: 20px;
        line-height: 1.4;
        font-weight: 800;
        margin: 0;
    }

    .section-description {
        color: #667085;
        font-size: 12px;
        line-height: 1.6;
        margin: 3px 0 7px;
    }

    .card-heading {
        color: #14532D;
        font-size: 16px;
        font-weight: 750;
        margin-bottom: 4px;
    }

    .card-description {
        color: #667085;
        font-size: 11px;
        line-height: 1.6;
        margin: 3px 0 7px;
    }

    /* ACCOUNT FIELDS */

    .field-label {
        color: #667085;
        font-size: 10px;
        font-weight: 750;
        letter-spacing: .4px;
        text-transform: uppercase;
        margin: 10px 0 5px;
    }

    .field-value {
        box-sizing: border-box;
        width: 100%;
        color: #344054;
        background: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-radius: 8px;
        padding: 10px 11px;
        font-size: 12px;
        line-height: 1.6;
        overflow-wrap: anywhere;
        word-break: break-word;
    }

    /* PROFILE PHOTO */

    .photo-panel {
        box-sizing: border-box;
        width: 100%;
        background: #F6FAF7;
        border: 1px solid #E1EEE5;
        border-radius: 13px;
        padding: 18px 12px;
        text-align: center;
        margin: 8px 0;
    }

    .avatar {
        display: flex;
        align-items: center;
        justify-content: center;
        width: 92px;
        height: 92px;
        border-radius: 50%;
        margin: 0 auto 10px;
        background: #EAF5EE;
        border: 3px solid #D3E9DB;
        color: #14532D;
        font-size: 34px;
        font-weight: 800;
    }

    .profile-name {
        color: #14532D;
        font-size: 17px;
        font-weight: 750;
        text-align: center;
        overflow-wrap: anywhere;
        margin-top: 8px;
    }

    .profile-email {
        color: #667085;
        font-size: 11px;
        text-align: center;
        overflow-wrap: anywhere;
        margin-top: 4px;
    }

    /* ACCOUNT SECURITY */

    .security-row {
        display: block;
        padding: 12px 0;
        border-bottom: 1px solid #EDF0F2;
    }

    .security-row:last-child {
        border-bottom: none;
    }

    .security-title {
        color: #26382D;
        font-size: 12px;
        font-weight: 750;
    }

    .security-description {
        color: #667085;
        font-size: 11px;
        line-height: 1.6;
        margin-top: 3px;
    }

    /* ACTIVITY CARDS */

    .activity-card {
        box-sizing: border-box;
        background: #EAF5EE;
        border: 1px solid #D3E9DB;
        border-radius: 12px;
        padding: 15px;
        min-height: 125px;
        height: 100%;
    }

    .activity-label {
        color: #42634F;
        font-size: 11px;
        font-weight: 650;
    }

    .activity-value {
        color: #14532D;
        font-size: 27px;
        font-weight: 800;
        margin-top: 4px;
    }

    /* RECENT ACTIVITY */

    .recent-item {
        display: flex;
        align-items: flex-start;
        gap: 12px;
        padding: 13px 0;
        border-bottom: 1px solid #EDF0F2;
    }

    .recent-item:last-child {
        border-bottom: none;
    }

    .recent-title {
        color: #26382D;
        font-size: 12px;
        line-height: 1.6;
        font-weight: 750;
        overflow-wrap: anywhere;
    }

    .recent-description {
        color: #667085;
        font-size: 11px;
        line-height: 1.75;
        margin-top: 4px;
        overflow-wrap: anywhere;
    }

    .recent-date {
        color: #98A2B3;
        font-size: 10px;
        margin-top: 6px;
    }

    /* BUTTONS */

    .stButton > button,
    .stFormSubmitButton > button {
        box-sizing: border-box !important;
        border-radius: 8px !important;
        min-height: 38px;
        font-size: 12px !important;
        font-weight: 650 !important;
        white-space: normal !important;
    }

    .stButton > button[kind="primary"],
    .stFormSubmitButton > button[kind="primary"] {
        background: #14532D !important;
        color: #FFFFFF !important;
        border: 1px solid #14532D !important;
    }

    .stButton > button[kind="primary"]:hover,
    .stFormSubmitButton > button[kind="primary"]:hover {
        background: #14532D !important;
        border-color: #14532D !important;
        color: #FFFFFF !important;
    }

    /* DELETE ACCOUNT BUTTON */

    .st-key-delete_account_button button,
    .st-key-confirm_account_delete button {
        background: #14532D !important;
        color: #FFFFFF !important;
        border: 1px solid #14532D !important;
        border-radius: 8px !important;
        font-weight: 700 !important;
    }

    .st-key-delete_account_button button:hover,
    .st-key-confirm_account_delete button:hover {
        background: #14532D !important;
        border-color: #14532D !important;
        color: #FFFFFF !important;
    }

    .delete-account-heading {
        color: #14532D;
        font-size: 14px;
        font-weight: 750;
        margin-bottom: 5px;
    }

    .delete-account-description {
        color: #667085;
        font-size: 11px;
        line-height: 1.7;
        margin-bottom: 12px;
    }

    @media (max-width: 768px) {
        [data-testid="stMainBlockContainer"] {
            padding: 3.5rem 0.8rem 1.5rem !important;
        }

        .profile-header {
            padding: 18px 16px !important;
            margin-bottom: 18px !important;
        }

        .activity-card {
            padding: 10px;
            min-height: 110px;
        }

        .activity-value {
            font-size: 22px;
        }

    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# HEADER
# ============================================================

render_page_header(
    "My Profile",
    "Manage your personal information, profile photo, account security and activity.",
)


# ============================================================
# PERSONAL INFORMATION + PROFILE PHOTO
# ============================================================

personal_col, photo_col = st.columns(
    [1.2, 1],
    gap="medium",
)


# ============================================================
# PERSONAL INFORMATION
# Edit Name is directly below Full Name and above Email Address.
# ============================================================

with personal_col:
    with st.container(border=True, height="stretch"):
        st.markdown(
            """
            <div class="card-heading">Personal Information</div>
            <div class="card-description">
                Your information is retrieved from your authenticated account.
            </div>
            """,
            unsafe_allow_html=True,
        )

        if st.session_state.profile_edit_mode:
            with st.form("profile_name_form"):
                edited_name = st.text_input(
                    "Full Name",
                    value=name,
                    max_chars=100,
                    placeholder="Enter your full name",
                )

                st.text_input(
                    "Email Address",
                    value=email,
                    disabled=True,
                )

                st.caption("Email address cannot be edited here.")

                save_col, cancel_col = st.columns(2)

                with save_col:
                    save_clicked = st.form_submit_button(
                        "Save Name",
                        type="primary",
                        width="stretch",
                    )

                with cancel_col:
                    cancel_clicked = st.form_submit_button(
                        "Cancel",
                        width="stretch",
                    )

            if save_clicked:
                new_name = edited_name.strip()

                if not new_name:
                    st.error("Name cannot be empty.")

                elif new_name == name:
                    st.session_state.profile_edit_mode = False
                    st.rerun()

                else:
                    response = api_request(
                        "PUT",
                        UPDATE_PROFILE_URL,
                        json={"name": new_name},
                    )

                    if response is not None and response.ok:
                        if isinstance(st.session_state.get("user"), dict):
                            st.session_state.user["name"] = new_name
                            st.session_state.user["full_name"] = new_name

                        st.session_state.profile_edit_mode = False
                        st.success("Name updated successfully.")
                        st.rerun()
                    else:
                        show_api_error(response, "updating your name")

            if cancel_clicked:
                st.session_state.profile_edit_mode = False
                st.rerun()

        else:
            st.markdown(
                '<div class="field-label">Full Name</div>'
                f'<div class="field-value">{safe_html(name)}</div>',
                unsafe_allow_html=True,
            )

            if st.button(
                "Edit Name",
                type="primary",
                key="edit_profile_name",
                width="stretch",
            ):
                st.session_state.profile_edit_mode = True
                st.rerun()

            st.markdown(
                '<div class="field-label">Email Address</div>'
                f'<div class="field-value">{safe_html(email)}</div>'
                '<div class="card-description" style="margin-top:7px">'
                'Email address cannot be edited here.'
                '</div>',
                unsafe_allow_html=True,
            )


# ============================================================
# PROFILE PHOTO
# ============================================================

with photo_col:
    with st.container(border=True, height="stretch"):
        st.markdown(
            """
            <div class="card-heading">Profile Photo</div>
            <div class="card-description">
                Personalize your account with a profile picture.
            </div>
            """,
            unsafe_allow_html=True,
        )

        photo_bytes = st.session_state.get("profile_photo_bytes")

        if photo_bytes:
            st.markdown(
                '<div class="photo-panel">'
                '<div style="font-size:10px;font-weight:750;'
                'letter-spacing:.5px;color:#14532D">'
                'YOUR PROFILE PHOTO</div></div>',
                unsafe_allow_html=True,
            )

            _, center, _ = st.columns([1, 2, 1])

            with center:
                st.image(
                    photo_bytes,
                    width="stretch",
                )

            st.markdown(
                f'<div class="profile-name">{safe_html(name)}</div>'
                f'<div class="profile-email">{safe_html(email)}</div>',
                unsafe_allow_html=True,
            )

            if st.button(
                "Remove Photo",
                key="remove_profile_photo",
                width="stretch",
            ):
                response = api_request(
                    "DELETE",
                    PROFILE_PHOTO_URL,
                )

                if response is not None and response.ok:
                    st.session_state.profile_photo_bytes = None
                    st.session_state.pop("profile_photo_uploader", None)
                    st.success("Profile photo removed.")
                    st.rerun()
                else:
                    show_api_error(response, "removing the profile photo")

        else:
            initial = name[0].upper() if name else "U"

            st.markdown(
                f"""
                <div class="photo-panel">
                    <div class="avatar">{safe_html(initial)}</div>
                    <div style="
                        color:#14532D;
                        font-size:17px;
                        font-weight:750;
                    ">{safe_html(name)}</div>
                    <div style="
                        color:#667085;
                        font-size:11px;
                        margin-top:4px;
                        overflow-wrap:anywhere;
                    ">{safe_html(email)}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            st.markdown("**Upload a new photo**")
            st.caption("PNG or JPG · Maximum 2 MB")

            uploaded_photo = st.file_uploader(
                "Choose profile photo",
                type=["png", "jpg", "jpeg"],
                key="profile_photo_uploader",
                label_visibility="collapsed",
            )

            if uploaded_photo is not None:
                photo_content = uploaded_photo.getvalue()

                if len(photo_content) > MAX_PHOTO_SIZE:
                    st.error("Photo must be 2 MB or smaller.")

                else:
                    st.image(
                        photo_content,
                        caption="Photo preview",
                        width=125,
                    )

                    if st.button(
                        "Upload Photo",
                        type="primary",
                        key="upload_profile_photo",
                        width="stretch",
                    ):
                        response = api_request(
                            "POST",
                            PROFILE_PHOTO_URL,
                            files={
                                "file": (
                                    uploaded_photo.name,
                                    photo_content,
                                    uploaded_photo.type,
                                )
                            },
                        )

                        if response is not None and response.ok:
                            st.session_state.profile_photo_bytes = (
                                photo_content
                            )
                            st.session_state.pop(
                                "profile_photo_uploader",
                                None,
                            )
                            st.success("Profile photo updated.")
                            st.rerun()
                        else:
                            show_api_error(response, "uploading the photo")


security_col, account_col = st.columns(
    [1.2, 1],
    gap="medium",
)


# ============================================================
# ACCOUNT SECURITY
# ============================================================

with security_col:
    st.markdown(
        """
        <div class="section-heading">Account Security</div>
        <div class="section-description">
            Check your current authenticated session.
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.container(border=True):
        has_token = bool(st.session_state.get("access_token"))
        has_user = isinstance(st.session_state.get("user"), dict)

        status_col, refresh_col = st.columns(
            [3, 1],
            vertical_alignment="center",
        )

        with status_col:
            if has_token and has_user:
                st.success("Authenticated session")
            elif has_token:
                st.warning("Access token found; user details unavailable.")
            else:
                st.error("No active access token.")

        with refresh_col:
            if st.button(
                "Refresh",
                key="refresh_security_status",
                width="stretch",
            ):
                response = api_request("GET", PROFILE_URL)

                if response is not None and response.ok:
                    st.session_state.security_verified = True
                    st.success("Backend accepted the session.")
                else:
                    st.session_state.security_verified = False
                    show_api_error(response, "verifying your session")

        if st.session_state.security_verified:
            st.info("The latest profile request succeeded.")

        st.markdown("---")

        st.markdown(
            """
            <div class="security-row">
                <div style="flex:1;min-width:0">
                    <div class="security-title">Authentication</div>
                    <div class="security-description">
                        Uses your current login token.
                    </div>
                </div>
            </div>
            <div class="security-row">
                <div style="flex:1;min-width:0">
                    <div class="security-title">Protected Session</div>
                    <div class="security-description">
                        Refresh checks whether the backend accepts your session.
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.caption(
            "Password changes, two-factor authentication and session revocation "
            "require dedicated backend endpoints."
        )


# ============================================================
# ACCOUNT INFORMATION + DELETE ACCOUNT
# ============================================================

with account_col:
    with st.container(border=True):
        st.markdown(
            """
            <div class="card-heading">Account Information</div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            '<div class="field-label">Account Type</div>'
            '<div class="field-value">CropValor Member</div>'
            '<div class="field-label">Member Since</div>'
            f'<div class="field-value">{safe_html(member_since)}</div>',
            unsafe_allow_html=True,
        )

        st.markdown(
            """
            <div style="
                margin-top:18px;
                padding-top:15px;
                border-top:1px solid #E2E8F0;
            ">
                <div class="delete-account-heading">
                    Delete Account
                </div>
                <div class="delete-account-description">
                    Permanently delete your account and associated data.
                    This action cannot be undone.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if not st.session_state.show_delete_confirmation:
            if st.button(
                "Delete Account",
                key="delete_account_button",
                type="primary",
                width="stretch",
            ):
                st.session_state.show_delete_confirmation = True
                st.rerun()

        else:
            st.warning(
                "Are you sure you want to permanently delete your account? "
                "This action cannot be undone."
            )

            confirm_col, cancel_col = st.columns(2)

            with confirm_col:
                if st.button(
                    "Confirm Delete",
                    key="confirm_account_delete",
                    type="primary",
                    width="stretch",
                ):
                    response = api_request("DELETE", DELETE_ACCOUNT_URL)

                    if response is not None and response.status_code in (
                        200, 202, 204
                    ):
                        clear_auth_session(st.session_state)
                        st.session_state["auth_notice"] = (
                            "Your account and associated data were deleted successfully."
                        )
                        st.session_state.pop("profile_photo_bytes", None)
                        st.session_state.pop("profile_edit_mode", None)
                        st.session_state.pop("show_delete_confirmation", None)
                        st.switch_page(LOGIN_PAGE)

                    else:
                        show_api_error(
                            response,
                            "deleting your account",
                        )

            with cancel_col:
                if st.button(
                    "Cancel",
                    key="cancel_account_delete",
                    width="stretch",
                ):
                    st.session_state.show_delete_confirmation = False
                    st.rerun()


# ============================================================
# YOUR ACTIVITY
# ============================================================

st.markdown("")

st.markdown(
    """
    <div class="section-heading">Your Activity</div>
    <div class="section-description">
        An overview calculated from your saved analysis history.
    </div>
    """,
    unsafe_allow_html=True,
)

activity_columns = st.columns(3, gap="small")

activity_items = [
    ("Total Analyses", len(history)),
    ("This Month", month_count),
    ("Crop Types", len(crop_set)),
]

for column, (label, value) in zip(
    activity_columns,
    activity_items,
):
    with column:
        st.markdown(
            f"""
            <div class="activity-card">
                <div class="activity-label">{safe_html(label)}</div>
                <div class="activity-value">{value}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )


# ============================================================
# RECENT ACTIVITY
# ============================================================

st.markdown("")

st.markdown(
    """
    <div class="section-heading">Recent Activity</div>
    <div class="section-description">
        Your five latest crop residue analyses and recommendations.
    </div>
    """,
    unsafe_allow_html=True,
)

with st.container(border=True):
    valid_history = [
        item for item in history
        if isinstance(item, dict)
    ]

    sorted_history = sorted(
        valid_history,
        key=lambda item: str(item_date(item)),
        reverse=True,
    )

    if not sorted_history:
        st.info(
            "No saved analyses are available yet. "
            "Your recent activity will appear here."
        )

    else:
        for item in sorted_history[:5]:
            crop = get_value(
                item,
                "crop",
                "crop_type",
                "crop_name",
                "residue_type",
                "residue",
                default="Crop Residue",
            )

            residue = get_value(
                item,
                "residue",
                "residue_type",
                "residue_name",
                default="",
            )

            pathway = get_value(
                item,
                "recommended_pathway",
                "recommendation",
                "suggested_use",
                "predicted_use",
                "recommended_use",
                default="",
            )

            quantity = get_value(
                item,
                "quantity_kg",
                "quantity",
                "residue_quantity",
                default="",
            )

            date_text = format_date(item_date(item))

            if isinstance(pathway, str) and any(
                "\u3400" <= char <= "\u9fff"
                for char in pathway
            ):
                pathway = (
                    "Open Analysis History to review the recommendation."
                )

            details = []

            if residue:
                details.append(f"Residue: {safe_html(residue)}")

            if quantity != "":
                details.append(f"Quantity: {safe_html(quantity)}")

            if pathway:
                details.append(
                    f"Recommended pathway: {safe_html(pathway)}"
                )

            details_html = "<br>".join(details) or (
                "Analysis saved successfully."
            )

            st.markdown(
                f"""
                <div class="recent-item">
                    <div style="flex:1;min-width:0">
                        <div class="recent-title">
                            Residue Analysis — {safe_html(crop)}
                        </div>
                        <div class="recent-description">
                            {details_html}
                        </div>
                        <div class="recent-date">
                            {safe_html(date_text)}
                        </div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )


# ============================================================
# FOOTER
# ============================================================

st.markdown(
    """
    <div style="
        text-align:center;
        color:#98A2B3;
        font-size:11px;
        padding:14px 0 0;
        border-top:1px solid #EEF1F4;
        margin-top:12px;
    ">
        CropValor · From Residue to a Greener Tomorrow
    </div>
    """,
    unsafe_allow_html=True,
)
