import streamlit as st
import pandas as pd
import requests
import base64
import json

st.set_page_config(page_title="P&ID AI", layout="wide")
st.title("P&ID AI Line List - Version 2")

api_key = st.text_input("Apni Gemini API Key Yaha Daalo", type="password")
kaam = st.selectbox("Kya banana hai?", ["Line List", "Equipment List", "valve MTO", "Valve List"])

if not api_key:
    st.warning("Pehle API Key daalo")
    st.stop()

uploaded = st.file_uploader("P&ID / Datasheet Upload Karo", type=["png","jpg","jpeg","pdf"])

if uploaded and st.button("AI Se Banao"):
    with st.spinner("AI padh raha hai..."):
        try:
            file_bytes = uploaded.read()
            b64 = base64.b64encode(file_bytes).decode()
            mime = "image/jpeg"
            if uploaded.type == "image/png": mime = "image/png"
            if uploaded.type == "application/pdf": mime = "application/pdf"

            if kaam == "Valve List":
                prompt = "Is drawing se Valve List banao. Har valve ke liye: Valve Tag, Valve Type, Size, Rating, Qty, Material, Service. Sirf JSON array me do."
            elif kaam == "Wall MTO":
                prompt = "Is drawing se Wall MTO banao. Har wall ke liye: Wall Type, Thickness, Length, Height, Area, Qty. Sirf JSON array me do."
            elif kaam == "Equipment List":
                prompt = "Is drawing se Equipment List banao. Har equipment ke liye: Tag No, Equipment Name, Qty, Capacity. Sirf JSON array me do."
            else:
                prompt = "Is P&ID se Line List banao. Har line ke liye: Line No, Size, Service, From, To, Material. Sirf JSON array me do."

            models_try = ["gemini-2.0-flash", "gemini-3-flash", "gemini-2.0-flash-lite"]
for model_name in models_try:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={api_key.strip()}"
            payload = {"contents": [{"parts": [{"text": prompt}, {"inline_data": {"mime_type": mime, "data": b64}}]}]}
            r = requests.post(url, json=payload, timeout=300)
            data = r.json()

            if "error" in data:
                st.error(f"Google ka Error: {data['error']['message']}")
                st.write(data)
                st.stop()

            text = data["candidates"][0]["content"]["parts"][0]["text"]
            start = text.find("[")
            end = text.rfind("]") + 1
            rows = json.loads(text[start:end])
            df = pd.DataFrame(rows)
            st.success("Ho gaya!")
            st.dataframe(df, use_container_width=True)
            st.download_button("Excel Download Karo", df.to_csv(index=False).encode(), "line_list.csv", "text/csv")
        except Exception as e:
            st.error(f"Error: {e}")
