import streamlit as st
import requests, json, base64

st.set_page_config(page_title="PID Software", layout="wide")
st.title("PID SOFTWARE - Aditya")
st.write("App chal gaya! Ab isme apna kaam kar.")

api_key = st.secrets.get("GEMINI_API_KEY", "")

prompt = st.text_area("Prompt likho")
uploaded = st.file_uploader("File daalo", accept_multiple_files=True)

if st.button("Generate"):
    if not api_key:
        st.error("Secrets me GEMINI_API_KEY nahi hai")
    else:
        st.success("Key mil gayi, ab Gemini se connect ho raha hai...")
        # yaha tera purana call_gemini function kaam karega
