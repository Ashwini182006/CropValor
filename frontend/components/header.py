"""Shared page heading component."""

import streamlit as st


def render_page_header(
    title,
    caption,
    eyebrow="CropValor / Smarter residue management",
    section_label=None,
):
    st.html(
        """
        <style>
        .st-key-shared_page_header {
            display: block !important;
            box-sizing: border-box;
            flex: 1 1 100% !important;
            width: 100% !important;
            max-width: 100% !important;
            min-width: 0 !important;
            align-self: stretch !important;
            margin: 0 0 18px !important;
            padding: 16px 24px 26px !important;
            border: 1px solid #DCE8DF;
            border-radius: 14px;
            background: linear-gradient(100deg, #FFFFFF 48%, #F3F8F4 100%);
            box-shadow: 0 10px 20px rgba(29, 43, 36, 0.045);
        }

        .st-key-shared_page_header [data-testid="stMarkdownContainer"] p {
            margin: 0;
            color: #14532D;
            font-size: 11px;
            font-weight: 700;
            line-height: 1.4;
            overflow-wrap: anywhere;
        }

        .st-key-shared_page_header h3 {
            margin: 5px 0 8px !important;
            color: #14532D;
            font-size: clamp(24px, 2.6vw, 30px);
            font-weight: 800;
            letter-spacing: -0.45px;
            line-height: 1.2;
            overflow-wrap: anywhere;
        }

        .st-key-shared_page_section_label {
            margin: 6px 0 !important;
        }

        .st-key-shared_page_section_label [data-testid="stMarkdownContainer"] p {
            line-height: 1.5;
        }

        .st-key-shared_page_header [data-testid="stCaptionContainer"] p {
            margin: 8px 0 0 !important;
            color: #65746B;
            font-size: 13px;
            line-height: 1.5;
            overflow-wrap: anywhere;
        }

        @media (max-width: 600px) {
            .st-key-shared_page_header {
                margin-bottom: 14px !important;
                padding: 13px 16px 20px !important;
                border-radius: 9px;
            }

            .st-key-shared_page_header h3 {
                font-size: clamp(22px, 6vw, 27px);
                letter-spacing: -0.3px;
            }

            .st-key-shared_page_header [data-testid="stCaptionContainer"] p {
                font-size: 12px;
            }
        }
        </style>
        """
    )

    with st.container(key="shared_page_header"):
        st.markdown(f"**{eyebrow}**")
        st.subheader(title)
        if section_label:
            with st.container(key="shared_page_section_label"):
                st.markdown(f"**{section_label}**")
        st.caption(caption)
