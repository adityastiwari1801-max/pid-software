import streamlit as st
import requests, base64
import pandas as pd
from PIL import Image

st.set_page_config(page_title="PID SOFTWARE", layout="wide")
st.title("PID SOFTWARE - Aditya")

st.write("### Enter API Key")
user_key = st.text_input("Paste Your Gemini API Key Here", type="password")
api_key = user_key or st.secrets.get("GEMINI_API_KEY", "")
if api_key:
    st.success("Key Ready")
else:
    st.warning("Key dalo")

if "lines" not in st.session_state:
    st.session_state.lines = []

# --- KAL WALA 2 BOX WALA ---
st.divider()
st.write("## 1. FLOW DEKHO")

c1, c2 = st.columns(2)
with c1:
    st.write("**Box 1 - P&ID (Zaroori)**")
    pid_file = st.file_uploader("P&ID ki Photo Daalo", type=["png","jpg","jpeg"], key="pid")
    if pid_file:
        st.image(pid_file, width=350)

with c2:
    st.write("**Box 2 - Process Data Sheet (Optional)**")
    pds_file = st.file_uploader("Process Data Sheet Daalo", type=["png","jpg","jpeg","pdf"], key="pds")
    if pds_file:
        st.success("PDS Mil Gayi!")
        if pds_file.type.startswith("image"):
            st.image(pds_file, width=350)

if st.button("FLOW DEKHO", use_container_width=True):
    if not api_key:
        st.error("Pehle Key dalo")
    elif not pid_file:
        st.warning("Pehle P&ID daalo bhai")
    else:
        with st.spinner("Flow nikal raha hu... PDS bhi dekh raha hu..."):
            img_bytes = pid_file.getvalue()
            b64 = base64.b64encode(img_bytes).decode()
            prompt = "Is P&ID ko dekh ke Flow batao aur Line List banao. Agar Process Data Sheet di hai to usse Size, Temp, Pressure bhi match karo. Format: Line No | From-To | Size | Service | Flow"
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={api_key}"
            payload = {"contents":[{"parts":[{"text":prompt},{"inline_data":{"mime_type":"image/jpeg","data":b64}}]}]}
            r = requests.post(url, json=payload)
            try:
                text = r.json()["candidates"][0]["content"]["parts"][0]["text"]
                st.success("Flow Mil Gaya!")
                st.write(text)
            except:
                st.error(f"Error: {r.text[:600]}")

# --- KAL WALI LINE LIST ---
st.divider()
st.write("## 2. LINE LIST ME ADD KARO")
with st.form("line_form"):
    a1, a2, a3, a4 = st.columns(4)
    line_no = a1.text_input("Line No", "100-RTL-0103")
    from_to = a2.text_input("From - To", "CR-01 to HE-01")
    size = a3.text_input("Size", '4"')
    service = a4.text_input("Service", "Crude")
    add = st.form_submit_button("LINE LIST ME ADD KARO")
    if add:
        st.session_state.lines.append({"Line No": line_no, "From-To": from_to, "Size": size, "Service": service})
        st.success(f"{line_no} Add Ho Gaya!")

st.subheader("Teri Line List")
if st.session_state.lines:
    df = pd.DataFrame(st.session_state.lines)
    st.dataframe(df, use_container_width=True)
    st.download_button("Excel Me Download", df.to_csv(index=False), "line_list.csv")
else:
    st.info("Abhi Line List Khali Hai")
