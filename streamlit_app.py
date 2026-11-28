import streamlit as st
import pandas as pd
import google.generativeai as genai
import json
from PIL import Image
import io

st.set_page_config(page_title="ADITYA SOFTWARE", layout="wide")
st.markdown("<h1 style='text-align:center; color:#38BDF8;'>ADITYA SOFTWARE</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align:center;'>P&ID + PROCESS DATA SHEET ➔ AUTO LINE LIST</p>", unsafe_allow_html=True)

# API Key - Streamlit Secrets me daal
api_key = st.secrets.get("GEMINI_API_KEY", "")
if api_key:
    genai.configure(api_key=api_key)

# --- 2 UPLOAD ---
c1, c2 = st.columns(2)
with c1:
    st.markdown("### 1. P&ID Upload Karo")
    pid_file = st.file_uploader("P&ID Image / PDF", type=["pdf","png","jpg","jpeg"], key="pid")
with c2:
    st.markdown("### 2. PROCESS DATA SHEET Upload Karo")
    pds_file = st.file_uploader("Process Data Sheet PDF / Image", type=["pdf","png","jpg","jpeg"], key="pds")

st.markdown("---")

if st.button("🚀 AUTO LINE LIST BANAO - AI SE", use_container_width=True):
    if not pid_file or not pds_file:
        st.warning("Bro dono file daal - P&ID bhi aur Process Data Sheet bhi, tabhi Temp-Pressure aayega.")
    elif not api_key:
        st.error("GEMINI_API_KEY Secrets me nahi hai.")
    else:
        with st.spinner("AI P&ID + Process Data Sheet padh raha hai... Temp, Pressure sab nikal raha hai..."):
            try:
                model = genai.GenerativeModel("gemini-1.5-flash")
                
                # Dono file ko image me convert
                pid_img = Image.open(pid_file)
                pds_img = Image.open(pds_file) if pds_file.type.startswith("image") else Image.open(pid_file)
                
                # Agar PDS PDF hai to usko text ki tarah bhi bhej denge
                prompt = """
                You are a Piping Engineer. Read P&ID image (first) and Process Data Sheet (second).
                For EACH line in P&ID, find its Design Pressure, Design Temperature, Operating Pressure, Operating Temperature from Process Data Sheet.
                DO NOT leave Temp/Pressure blank. If Process Data Sheet has value, use it. If not, use standard engineering estimate based on fluid/service.
                Return ONLY JSON array, no extra text.
                Each object must have EXACTLY these 16 keys:
                "Line Number", "Fluid / Service", "Line Size (NPS)", "Piping Material Class / Specification", "From–To Equipment", "Design Pressure", "Design Temperature", "Operating Pressure", "Operating Temperature", "Corrosion Allowance", "Insulation Type and Thickness", "Heat Tracing", "Hydrotest Pressure", "NDE Requirements", "Pipe Schedule", "Remarks"
                Example: [{"Line Number": "2-P-101", "Fluid / Service": "Process Water", ...}]
                """
                # PDS PDF ke liye
                if pds_file.type == "application/pdf":
                    pds_bytes = pds_file.getvalue()
                    resp = model.generate_content([prompt, pid_img, {"mime_type":"application/pdf", "data": pds_bytes}])
                else:
                    resp = model.generate_content([prompt, pid_img, pds_img])
                
                text = resp.text.replace("```json","").replace("```","").strip()
                data = json.loads(text)
                st.session_state["auto_data"] = data
                st.success(f"Ho gaya bro! {len(data)} lines automatically ban gayi - Process Data Sheet se Temp-Pressure ke saath!")
            except Exception as e:
                st.error(f"Error: {e}")
                st.info("Image thoda saaf daal, aur Process Data Sheet me Temp-Pressure saaf dikhna chahiye.")

# --- AUTO TABLE ---
if "auto_data" in st.session_state and st.session_state["auto_data"]:
    df = pd.DataFrame(st.session_state["auto_data"])
    st.markdown("### FINAL LINE LIST - AUTO GENERATED - ADITYA SOFTWARE")
    st.dataframe(df, use_container_width=True)
    st.download_button("📥 DOWNLOAD EXCEL", df.to_csv(index=False).encode(), "Aditya_Software_Auto_Line_List.csv")
    if st.button("Clear All"):
        st.session_state["auto_data"] = []
        st.rerun()
