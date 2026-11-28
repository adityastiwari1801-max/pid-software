import streamlit as st
import requests, base64

st.set_page_config(page_title="PID Software", layout="wide")
st.title("PID SOFTWARE - Aditya")

api_key = st.secrets.get("GEMINI_API_KEY", "")

prompt = st.text_area("Prompt likho", "Is photo me dikh rahe saare equipment, pipe, valve aur connection ko dekh kar ek clean P&ID diagram banao. Har equipment ka naam aur number likho.")
uploaded = st.file_uploader("Photo daalo", type=["jpg","png","jpeg"], accept_multiple_files=True)

if st.button("Generate"):
    if not api_key:
        st.error("Secrets me GEMINI_API_KEY nahi hai")
    elif not uploaded:
        st.warning("Pehle photo daalo")
    else:
        with st.spinner("Gemini photo dekh raha hai..."):
            parts = [{"text": prompt}]
            for f in uploaded:
                b64 = base64.b64encode(f.getvalue()).decode()
                parts.append({"inline_data": {"mime_type": f.type, "data": b64}})
            
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash:generateContent?key={api_key}"
            r = requests.post(url, json={"contents": [{"parts": parts}]}, timeout=120)
            
            if r.status_code == 200:
                ans = r.json()["candidates"][0]["content"]["parts"][0]["text"]
                st.success("Ho gaya!")
                st.write(ans)
            else:
                st.error(f"Error: {r.status_code} - {r.text[:500]}")
