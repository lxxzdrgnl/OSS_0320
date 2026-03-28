# frontend/styles/aurora.py
import os
import streamlit as st

_CSS_PATH = os.path.join(os.path.dirname(__file__), "main.css")


def inject_aurora_css():
    with open(_CSS_PATH, "r") as f:
        css = f.read()
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
