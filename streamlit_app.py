import streamlit as st
import pandas as pd
import requests, json, base64

st.set_page_config(page_title="ADITYA SOFTWARE", layout="wide")
st.markdown("<h1 style='text-align:center; color:#38BDF8;'>ADITYA SOFTWARE</h1>", unsafe_allow_html=True)

# --- API KEY - Secrets me nahi hai to yaha daal sakta hai ---
st.sidebar.markdown("### API KEY")
api_key = st.secrets.get("GEMINI_API_KEY", "")
if not api_key:
    api_key = st.sidebar.text_input("GEMINI API KEY yaha paste kar", type="password", help="Secrets me daalne ke baad ye chup jayega")
    st.sidebar.info("Secrets me daalne ke liye: Manage App > Secrets > GEMINI_API_KEY = \"teri key\"")

def call_gemini(prompt, files):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={api_key}"
    parts = [{"text": prompt}]
    for f in files:
        parts.append({"inline_data": {"mime_type": f.type, "data": base64.b64encode(f.getvalue()).decode()}})
    r = requests.post(url, json={"contents": [{"parts": parts}]}, timeout=120)
    j = r.json()
    text = j["candidates"][0]["content"]["parts"][0]["text"].replace("```json","").replace("```","").strip()
    return json.loads(text)

COLS = ["Line Number","Fluid / Service","Line Size (NPS)","Piping Material Class / Specification","From–To Equipment","Design Pressure","Design Temperature","Operating Pressure","Operating Temperature","Corrosion Allowance","Insulation Type and Thickness","Heat Tracing","Hydrotest Pressure","NDE Requirements","Pipe Schedule","Remarks"]

# ============ OPTION 1 : SIRF LINE LIST - BAS 1 FILE ============
st.markdown("### OPTION 1 : LINE LIST CHAHIYE? - BAS 1 FILE KAFI HAI")
pid_file = st.file_uploader("P&ID / Line List ka PDF ya Image daalo", type=["pdf","png","jpg","jpeg"], key="pid1")

if st.button("📋 SIRF LINE LIST BANAO", use_container_width=True):
    if not pid_file:
        st.warning("Pehle 1 file to daal bro!")
    elif not api_key:
        st.error("API Key daal pehle - Sidebar me ya Secrets me.")
    else:
        with st.spinner("Line List ban rahi hai..."):
            prompt = f"""Read this P&ID / Line List. Extract ALL lines. Return ONLY JSON array. Each object must have EXACTLY these keys: {COLS}. If Temp/Pressure not in this file, leave it blank or estimate - don't fail."""
            data = call_gemini(prompt, [pid_file])
            st.session_state["data"] = data
            st.success(f"Ho gaya! {len(data)} lines ki Line List ban gayi - Sirf 1 file se!")

st.markdown("---")

# ============ OPTION 2 : PROCESS DATA SHEET - TEMP / PRESSURE KE LIYE ============
st.markdown("### OPTION 2 : OVERALL PRESSURE / TEMP CHAHIYE? - PROCESS DATA SHEET WALA BUTTON")
st.info("Jisko Line List ke saath Temp-Pressure bhi chahiye, wo ye button dabaye. Ye compulsory NAHI hai.")
pds_file = st.file_uploader("Process Data Sheet ka PDF / Image daalo", type=["pdf","png","jpg","jpeg"], key="pds1")

if st.button("🌡️ PROCESS DATA SHEET SE TEMP / PRESSURE BHARO", use_container_width=True):
    if not pid_file:
        st.warning("Pehle upar wali P&ID wali file to daal!")
    elif not pds_file:
        st.warning("Process Data Sheet wali file daal bro!")
    elif not api_key:
        st.error("API Key daal pehle.")
    else:
        with st.spinner("Process Data Sheet check karke Temp-Pressure bhar raha hu..."):
            prompt = f"""You are Piping Engineer. First file is P&ID, second is Process Data Sheet. For EACH line in P&ID, find Design Pressure, Design Temperature, Operating Pressure, Operating Temperature from Process Data Sheet and fill them. Return ONLY JSON array with EXACTLY these keys: {COLS}."""
            data = call_gemini(prompt, [pid_file, pds_file])
            st.session_state["data"] = data
            st.success(f"Ho gaya! {len(data)} lines - Ab Temp-Pressure ke saath full Line List ban gayi!")

# ============ FINAL TABLE ============
if "data" in st.session_state and st.session_state["data"]:
    df = pd.DataFrame(st.session_state["data"])
    st.markdown("### FINAL LINE LIST - ADITYA SOFTWARE")
    st.dataframe(df, use_container_width=True)
    st.download_button("📥 DOWNLOAD EXCEL", df.to_csv(index=False).encode(), "Aditya_Software_Line_List.csv")
