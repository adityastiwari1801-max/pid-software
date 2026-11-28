import streamlit as st
import pandas as pd
import requests
import base64
import json

st.set_page_config(page_title="P&ID AI Line List", layout="wide")
st.title("P&ID AI Line List - Version 2")

api_key = st.text_input("Apni Gemini API Key Yaha Daalo", type="password")

if not api_key:
    st.warning("Pehle API Key daalo")
    st.stop()

uploaded = st.file_uploader("P&ID / Datasheet Upload Karo", type=["png","jpg","jpeg","pdf"])

if uploaded and st.button("AI Se Line List Banao"):
    with st.spinner("AI P&ID padh raha hai... 20 sec ruko"):
        try:
            file_bytes = uploaded.read()
            b64 = base64.b64encode(file_bytes).decode()
            mime = "image/jpeg" if uploaded.type != "application/pdf" else "application/pdf"
            if uploaded.type == "image/png":
                mime = "image/png"

            prompt = "Is P&ID / Datasheet se line list banao. Har line ke liye: Line No, Size, Service, From, To, Material, Insulation, Pressure, Temperature nikalo. Sirf JSON array me jawab do, jaise: [{\"Line No\":\"...\",\"Size\":\"...\",\"Service\":\"...\",\"From\":\"...\",\"To\":\"...\",\"Material\":\"...\",\"Insulation\":\"...\",\"Pressure\":\"...\",\"Temperature\":\"...\"}]"

            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
            payload = {"contents": [{"parts": [{"text": prompt}, {"inline_data": {"mime_type": mime, "data": b64}}]}]}
            r = requests.post(url, json=payload, timeout=120)
            data = r.json()
            text = data["candidates"][0]["content"]["parts"][0]["text"]
            # JSON nikalna
            start = text.find("[")
            end = text.rfind("]") + 1
            rows = json.loads(text[start:end])
            df = pd.DataFrame(rows)
            st.success("Ho gaya!")
            st.dataframe(df, use_container_width=True)
            st.download_button("Excel Download Karo", df.to_csv(index=False).encode(), "line_list.csv", "text/csv")
        except Exception as e:
            st.error(f"Error: {e}")
