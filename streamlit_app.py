import streamlit as st
import pandas as pd
import json

st.title("P&ID AI Line List - Version 2")
st.write("P&ID / Datasheet daalo, AI Line List bana dega")

api_key = st.text_input("Apni Gemini API Key Yaha Daalo", type="password")
uploaded = st.file_uploader("P&ID Photo ya PDF Daalo", type=["png","jpg","jpeg","pdf"])

if uploaded and api_key:
    if st.button("AI Se Line List Banao"):
        try:
            import google.generativeai as genai
            genai.configure(api_key=api_key)
            model = genai.GenerativeModel("gemini-1.5-flash")
            
            prompt = """Is P&ID / Datasheet ko padho aur Line List banao.
            Har line ke liye ye nikaalo: Line Number, From-To, Service, Size, Material, Pressure, Temperature, Capacity.
            Sirf JSON array me jawab do, jaise: [{"Line No":"...","From-To":"...","Service":"...","Size":"...","Material":"...","Pressure":"...","Temperature":"...","Capacity":"..."}]"""
            
            if uploaded.type == "application/pdf":
                data = uploaded.read()
                res = model.generate_content([prompt, {"mime_type":"application/pdf","data":data}])
            else:
                from PIL import Image
                img = Image.open(uploaded)
                res = model.generate_content([prompt, img])
            
            text = res.text.replace("```json","").replace("```","").strip()
            rows = json.loads(text)
            df = pd.DataFrame(rows)
            st.success("Ho Gaya! AI ne Line List Bana Di")
            st.dataframe(df, use_container_width=True)
            st.download_button("Excel Download Karo", df.to_csv(index=False).encode(), "ai_line_list.csv")
        except Exception as e:
            st.error(f"Error: {e}")
else:
    st.info("Pehle API Key aur File daalo")

st.divider()
st.subheader("Manual Entry Bhi Hai")
if "data" not in st.session_state:
    st.session_state.data = []
ln = st.text_input("Line Number")
if st.button("Manual Add"):
    if ln:
        st.session_state.data.append([ln])
        st.success("Add Ho Gaya")
