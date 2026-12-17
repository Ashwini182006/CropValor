import base64
from pathlib import Path

import streamlit as st

from auth_guard import render_sidebar
from responsive_layout import apply_responsive_layout


st.set_page_config(
    page_title="Home | Cropvalor",
    layout="wide",
    initial_sidebar_state="expanded",
)

apply_responsive_layout()

current_user = st.session_state.get("user")
is_authenticated = bool(
    st.session_state.get("access_token")
    and isinstance(current_user, dict)
)
home_background_image = base64.b64encode(
    (
        Path(__file__).parent
        / "assets"
        / "images"
        / "analysis_welcome_background.jpg"
    ).read_bytes()
).decode("ascii")
home_logo = base64.b64encode(
    (Path(__file__).parent / "assets" / "agroresidue_ai_logo.svg").read_bytes()
).decode("ascii")

st.markdown(
    """
    <style>
    @import url(
        'https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap'
    );

    html,
    body,
    [class*="css"] {
        font-family: 'Inter', sans-serif !important;
    }

    [data-testid="stAppViewContainer"] {
        background: #153D2B !important;
        background-image:
            linear-gradient(
                180deg,
                rgba(21, 61, 43, 0.28) 0%,
                rgba(21, 61, 43, 0.36) 42%,
                rgba(21, 61, 43, 0.72) 100%
            ),
            linear-gradient(
                90deg,
                rgba(21, 61, 43, 0.55) 0%,
                rgba(21, 61, 43, 0.25) 58%,
                transparent 100%
            ),
            url("data:image/jpeg;base64,__HOME_BACKGROUND_IMAGE__");
        background-position: center top;
        background-repeat: no-repeat;
        background-size: cover;
        background-attachment: fixed;
    }

    [data-testid="stHeader"] {
        background: transparent !important;
    }

    body [data-testid="stSidebar"],
    body [data-testid="stSidebar"] > div:first-child {
        background: #153D2B !important;
    }

    body [data-testid="stSidebar"] * {
        color: #F5F3E9 !important;
    }

    body [data-testid="stSidebar"] hr {
        border-color: rgba(183, 203, 168, 0.3) !important;
    }

    body [data-testid="stSidebar"] [data-testid="stPageLink"]:hover {
        background: #527C5B !important;
    }

    body [data-testid="stSidebar"] .stButton > button {
        border-color: #527C5B !important;
        background: #527C5B !important;
        color: #F5F3E9 !important;
    }

    body [data-testid="stSidebar"] .stButton > button:hover {
        border-color: #B7CBA8 !important;
        background: #153D2B !important;
    }

    [data-testid="stMain"] {
        min-height: 100vh;
        background-image:
            linear-gradient(
                180deg,
                rgba(21, 61, 43, 0.28) 0%,
                rgba(21, 61, 43, 0.36) 42%,
                rgba(21, 61, 43, 0.72) 100%
            ),
            linear-gradient(
                90deg,
                rgba(21, 61, 43, 0.55) 0%,
                rgba(21, 61, 43, 0.25) 58%,
                transparent 100%
            ),
            url("data:image/jpeg;base64,__HOME_BACKGROUND_IMAGE__");
        background-position: center;
        background-repeat: no-repeat;
        background-size: cover;
        background-attachment: fixed;
    }

    [data-testid="stMainBlockContainer"] {
        box-sizing: border-box;
        width: 100% !important;
        max-width: 100% !important;
        padding: 16px clamp(24px, 3.3vw, 48px) 36px !important;
        background: transparent !important;
    }

    .home-topbar {
        display: flex;
        align-items: center;
        justify-content: flex-end;
        height: 38px;
        color: rgba(245, 243, 233, 0.94);
        font-size: 12px;
        font-weight: 600;
    }

    .home-language {
        padding: 0 10px;
        white-space: nowrap;
    }

    .home-hero {
        max-width: 820px;
        margin-top: clamp(22px, 4vh, 42px);
        color: #F5F3E9;
    }

    .home-eyebrow {
        display: flex;
        align-items: center;
        gap: 11px;
        margin-bottom: 14px;
        color: #F5F3E9;
        font-size: clamp(22px, 2.8vw, 34px);
        font-weight: 800;
        letter-spacing: -0.6px;
        line-height: 1.12;
    }

    .home-brand-logo {
        display: block;
        width: 38px;
        height: 38px;
        flex: 0 0 38px;
    }

    .home-hero h1 {
        max-width: 700px;
        margin: 0;
        color: #F5F3E9 !important;
        font-size: clamp(30px, 3.2vw, 44px);
        font-weight: 700;
        letter-spacing: -0.8px;
        line-height: 1.14;
    }

    .home-hero h1 span {
        color: #F5F3E9 !important;
    }

    .home-hero-copy {
        max-width: 560px;
        margin: 20px 0 0;
        color: rgba(245, 243, 233, 0.94);
        font-size: 15px;
        line-height: 1.65;
    }

    .home-topbar-signin button {
        height: 36px !important;
        min-height: 36px !important;
        padding: 0 14px !important;
        border: 1px solid rgba(245, 243, 233, 0.68) !important;
        border-radius: 20px !important;
        background: rgba(21, 61, 43, 0.48) !important;
        color: #F5F3E9 !important;
        font-size: 12px !important;
    }

    .home-topbar-signin button:hover {
        background: #B7CBA8 !important;
        border-color: #B7CBA8 !important;
        color: #153D2B !important;
    }

    .st-key-home_actions {
        margin-top: 27px !important;
    }

    .st-key-home_actions .stButton > button {
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        height: 46px !important;
        min-height: 46px !important;
        padding: 0 18px !important;
        border-radius: 10px !important;
        font-size: 13px !important;
        font-weight: 650 !important;
        white-space: nowrap !important;
    }

    .st-key-home_actions_primary button {
        border: 1px solid #287A50 !important;
        background: #287A50 !important;
        color: #FFFFFF !important;
    }

    .st-key-home_actions_primary button:hover,
    .st-key-home_actions_primary button:focus,
    .st-key-home_actions_primary button:focus-visible,
    .st-key-home_actions_primary button:active {
        border-color: #287A50 !important;
        background: #1F6240 !important;
        color: #FFFFFF !important;
    }

    .st-key-home_actions_secondary button {
        border: 1px solid #F5F3E9 !important;
        background: #F5F3E9 !important;
        color: #153D2B !important;
    }

    .st-key-home_actions_secondary button:hover {
        background: #B7CBA8 !important;
        border-color: #B7CBA8 !important;
    }

    .home-divider {
        height: 1px;
        margin: 28px 0 22px;
        background: rgba(183, 203, 168, 0.4);
    }

    .home-section-kicker {
        margin-bottom: 7px;
        color: #B7CBA8;
        font-size: 9px;
        font-weight: 750;
        letter-spacing: 1.25px;
        text-transform: uppercase;
    }

    .home-section-kicker::before {
        display: inline-block;
        width: 19px;
        height: 2px;
        margin: 0 12px 3px 0;
        background: #D6B36A;
        content: "";
    }

    .home-section-title {
        margin: 0;
        color: #F5F3E9 !important;
        font-size: clamp(21px, 2.2vw, 25px);
        font-weight: 750;
        letter-spacing: -0.35px;
        line-height: 1.25;
    }

    .home-section-copy {
        max-width: 640px;
        margin: 7px 0 0;
        color: rgba(245, 243, 233, 0.9);
        font-size: 13px;
        line-height: 1.6;
    }

    .home-steps {
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        grid-auto-rows: 1fr;
        align-items: stretch;
        gap: 18px;
        margin-top: 20px;
    }

    .home-step-card {
        position: relative;
        display: flex;
        flex-direction: column;
        box-sizing: border-box;
        height: 100%;
        min-width: 0;
        min-height: 152px;
        padding: 18px;
        border: 1px solid rgba(183, 203, 168, 0.55);
        border-radius: 13px;
        background: rgba(21, 61, 43, 0.82);
        backdrop-filter: blur(7px);
    }

    .home-step-top {
        display: flex;
        align-items: center;
        gap: 12px;
        margin-bottom: 14px;
    }

    .home-step-number {
        display: grid;
        width: 32px;
        height: 32px;
        flex: 0 0 32px;
        place-items: center;
        border-radius: 50%;
        background: #F5F3E9;
        color: #153D2B;
        font-size: 11px;
        font-weight: 800;
    }

    .home-step-card h3 {
        margin: 0 0 8px;
        color: #F5F3E9;
        font-size: 15px;
        font-weight: 650;
        line-height: 1.4;
    }

    .home-step-card p {
        margin: 0;
        color: #F5F3E9;
        font-size: 13px;
        line-height: 1.6;
    }

    @media (max-width: 900px) {
        .home-steps {
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 16px;
        }

    }

    @media (max-width: 600px) {
        [data-testid="stMainBlockContainer"] {
            padding: 10px 16px 26px !important;
        }

        .home-topbar {
            height: 34px;
        }

        .home-hero {
            margin-top: 18px;
        }

        .home-eyebrow {
            margin-bottom: 10px;
            font-size: clamp(21px, 6vw, 28px);
        }

        .home-hero h1 {
            font-size: clamp(28px, 7.2vw, 36px);
        }

        .home-hero-copy {
            font-size: 13px;
            line-height: 1.6;
        }

        .home-hero-copy br,
        .home-step-card p br {
            display: none;
        }

        .st-key-home_actions .stButton > button {
            min-height: 46px !important;
            height: auto !important;
            padding: 9px 12px !important;
            white-space: normal !important;
        }

        .home-steps {
            grid-template-columns: 1fr;
            gap: 12px;
        }

        .home-step-card {
            min-height: 136px;
            padding: 16px;
        }
    }
    </style>
    """.replace("__HOME_BACKGROUND_IMAGE__", home_background_image).replace(
        "__HOME_LOGO__", home_logo
    ),
    unsafe_allow_html=True,
)

render_sidebar(current_user if is_authenticated else None)


def open_destination(destination):
    user = st.session_state.get("user")
    authenticated = bool(
        st.session_state.get("access_token")
        and isinstance(user, dict)
    )

    if authenticated:
        st.switch_page(destination)

    st.session_state["auth_redirect_page"] = destination
    st.session_state["auth_notice"] = (
        "Please log in first to start a new analysis. "
        "If you don't have an account, create one."
    )
    st.switch_page("pages/8_Login.py")


topbar_spacer, language_column, signin_column = st.columns([8, 1.15, 1.05])
with language_column:
    st.markdown(
        '<div class="home-topbar">English</div>',
        unsafe_allow_html=True,
    )
with signin_column:
    if not is_authenticated:
        with st.container(key="home_topbar_signin"):
            if st.button(
                "Sign In",
                key="home_sign_in",
                use_container_width=True,
            ):
                st.switch_page("pages/8_Login.py")

st.markdown(
    """
    <section class="home-hero">
        <div class="home-eyebrow">
            <img class="home-brand-logo" src="data:image/svg+xml;base64,__HOME_LOGO__" alt="">
            Cropvalor
        </div>
        <h1>
            Turn crop residue into<br>
            <span>the right opportunity.</span>
        </h1>
        <p class="home-hero-copy">
            Get practical recommendations and see your residue's<br>
            potential impact.
        </p>
    </section>
    """.replace("__HOME_LOGO__", home_logo),
    unsafe_allow_html=True,
)

with st.container(key="home_actions"):
    action_column, history_column, _ = st.columns([1.3, 1.3, 3.5], gap="small")
    with action_column:
        with st.container(key="home_actions_primary"):
            if st.button(
                "Start a New Analysis",
                type="primary",
                use_container_width=True,
                key="home_start_analysis",
            ):
                open_destination("pages/2_New_Analysis.py")
    with history_column:
        with st.container(key="home_actions_secondary"):
            if st.button(
                "Browse Analysis History",
                use_container_width=True,
                key="home_browse_history",
            ):
                open_destination("pages/3_History.py")

st.markdown(
    """
    <div class="home-divider"></div>
    <section class="home-how-it-works">
        <div class="home-section-kicker">A clear path forward</div>
        <h2 class="home-section-title">How it works</h2>
        <p class="home-section-copy">
            Move from your farm details to an informed next step in four simple stages.
        </p>
        <div class="home-steps">
            <article class="home-step-card">
                <div class="home-step-top">
                    <div class="home-step-number">01</div>
                </div>
                <h3>Share the details</h3>
                <p>Enter residue type, quantity,<br>and location.</p>
            </article>
            <article class="home-step-card">
                <div class="home-step-top">
                    <div class="home-step-number">02</div>
                </div>
                <h3>Review the analysis</h3>
                <p>See the insights generated<br>from your inputs.</p>
            </article>
            <article class="home-step-card">
                <div class="home-step-top">
                    <div class="home-step-number">03</div>
                </div>
                <h3>Explore options</h3>
                <p>Compare recommendations,<br>impact, and estimates.</p>
            </article>
            <article class="home-step-card">
                <div class="home-step-top">
                    <div class="home-step-number">04</div>
                </div>
                <h3>Plan your next step</h3>
                <p>Use the results to guide<br>local follow-up.</p>
            </article>
        </div>
    </section>
    """,
    unsafe_allow_html=True,
)
    