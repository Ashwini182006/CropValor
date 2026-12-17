import streamlit as st


def apply_responsive_layout():
    st.markdown(
        """
        <style>
        [data-testid="stMainBlockContainer"],
        .block-container {
            width: 100% !important;
            max-width: 100% !important;
            padding-left: clamp(0.75rem, 2vw, 2rem) !important;
            padding-right: clamp(0.75rem, 2vw, 2rem) !important;
        }

        [data-testid="stHorizontalBlock"] {
            flex-wrap: wrap !important;
            align-items: stretch !important;
        }

        [data-testid="stHorizontalBlock"] > [data-testid="column"] {
            min-width: 0 !important;
            max-width: 100% !important;
        }

        [data-testid="stImage"] img,
        [data-testid="stPlotlyChart"],
        [data-testid="stDataFrame"],
        [data-testid="stTable"] {
            max-width: 100% !important;
        }

        [data-testid="stMarkdownContainer"],
        [data-testid="stMarkdownContainer"] pre {
            overflow-wrap: anywhere;
        }

        @media (max-width: 900px) {
            [data-testid="stHorizontalBlock"] > [data-testid="column"] {
                flex: 1 1 calc(50% - 0.75rem) !important;
                width: calc(50% - 0.75rem) !important;
            }

            [data-testid="stMainBlockContainer"],
            .block-container {
                padding-left: 1.25rem !important;
                padding-right: 1.25rem !important;
            }
        }

        @media (max-width: 600px) {
            [data-testid="stHorizontalBlock"] > [data-testid="column"] {
                flex: 1 1 100% !important;
                width: 100% !important;
            }

            [data-testid="stMainBlockContainer"],
            .block-container {
                padding-left: 0.75rem !important;
                padding-right: 0.75rem !important;
            }

            [data-testid="stSidebar"] {
                min-width: 0 !important;
            }

            .stButton > button,
            .stDownloadButton > button,
            .stFormSubmitButton > button {
                max-width: 100%;
                white-space: normal !important;
                overflow-wrap: anywhere;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
