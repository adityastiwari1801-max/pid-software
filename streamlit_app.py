import streamlit as st
import pandas as pd
import requests
import json
import base64

st.set_page_config(page_title="ADITYA SOFTWARE", layout="wide")
st.markdown("<h1 style='text-align:center; color:#38BDF8;'>ADITYA SOFTWARE</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align:center;'>P&ID + PROCESS DATA SHEET ➔ AUTO LINE LIST - NO MANUAL</p>", unsafe_allow_html=True)

api_key = st.secrets.get("GEMINI_API_KEY", "")

c1, c2 = st.columns(2)
with c1:
    st.markdown("### 1. P&ID Upload Karo")
    pid_file = st.file_uploader("P&ID Image / PDF", type=["pdf","png","jpg","jpeg"], key="pid")
with c2:
    st.markdown("### 2. PROCESS DATA SHEET Upload Karo")
    pds_file = st.file_uploader("Process Data Sheet PDF / Image", type=["pdf","png","jpg","jpeg"], key="pds")

if st.button("🚀 AUTO LINE LIST BANAO - AI SE", use_container_width=True):
    if not pid_file or not pds_file:
        st.warning("Bro dono file daal - P&ID bhi aur Process Data Sheet bhi.")
    elif not api_key:
        st.error("GEMINI_API_KEY Secrets me nahi hai.")
    else:
        with st.spinner("AI P&ID + Process Data Sheet padh raha hai... Temp-Pressure auto nikal raha hai..."):
            try:
                def to_b64(f):
                    return base64.b64encode(f.getvalue()).decode()
                pid_b64 = to_b64(pid_file)
                pds_b64 = to_b64(pds_file)
                pid_mime = pid_file.type
                pds_mime = pds_file.type

                prompt = """You are a Piping Engineer. Read P&ID (first file) and Process Data Sheet (second file).
                For EACH line in P&ID, find its Design Pressure, Design Temperature, Operating Pressure, Operating Temperature from Process Data Sheet.
                DO NOT leave Temp/Pressure blank. Use Process Data Sheet value. If not found, estimate from fluid/service.
                Return ONLY JSON array, no extra text.
                Each object must have EXACTLY these 16 keys:
                "Line Number", "Fluid / Service", "Line Size (NPS)", "Piping Material Class / Specification", "From–To Equipment", "Design Pressure", "Design Temperature", "Operating Pressure", "Operating Temperature", "Corrosion Allowance", "Insulation Type and Thickness", "Heat Tracing", "Hydrotest Pressure", "NDE Requirements", "Pipe Schedule", "Remarks"
                """

                url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={api_key}"
                payload = {"contents": [{"parts": [{"text": prompt}, {"inline_data": {"mime_type": pid_mime, "data": pid_b64}}, {"inline_data": {"mime_type": pds_mime, "data": pds_b64}}]}]}
                r = requests.post(url, json=payload, timeout=120)
                j = r.json()
                text = j["candidates"][0]["content"]["parts"][0]["text"].replace("```json","").replace("```","").strip()
                data = json.loads(text)
                st.session_state["auto_data"] = data
                st.success(f"Ho gaya bro! {len(data)} lines automatically ban gayi - Process Data Sheet se Temp-Pressure ke saath!")
            except Exception as e:
                st.error(f"Error: {e}")

if "auto_data" in st.session_state and st.session_state["auto_data"]:
    df = pd.DataFrame(st.session_state["auto_data"])
    st.markdown("### FINAL LINE LIST - AUTO GENERATED - ADITYA SOFTWARE")
    st.dataframe(df, use_container_width=True)
    st.download_button("📥 DOWNLOAD EXCEL", df.to_csv(index=False).encode(), "Aditya_Software_Auto_Line_List.csv")
