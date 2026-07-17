import streamlit as st

def render_uploader():
    return st.file_uploader("📂 اسحب ملفات PDF هنا", type=["pdf"], accept_multiple_files=True)
