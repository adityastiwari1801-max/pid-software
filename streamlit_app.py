import streamlit as st
import requests, base64, io
import pandas as pd
from PIL import Image

st.set_page_config(page_title="PID Software", layout="wide")
st.title("PID SOFTWARE - Aditya")

st.write("### Enter API Key")
user_key = st.text_input("Paste Your Gemini API Key Here", type="password")
api_key = user_key or st.secrets.get("GEMINI_API_KEY", "")
if api_key:
    st.success("Key Ready")
else:
    st.warning("Key dalo")

# --- LINE LIST MEMORY ---
if "lines" not in st.session_state:
    st.session_state.lines = []

# --- 1. FLOW WALA BUTTON SE START ---
st.divider()
st.write("## 1. FLOW DEKHO")

uploaded = st.file_uploader("P&ID ki Photo Daalo", type=["png","jpg","jpeg"])

if uploaded:
    st.image(uploaded, caption="Teri P&ID", width=500)

if st.button("FLOW DEKHO", use_container_width=True):
    if not api_key:
        st.error("Pehle Key dalo")
    elif not uploaded:
        st.warning("Pehle P&ID daalo bhai")
    else:
        with st.spinner("Flow nikal raha hu..."):
            img_bytes = uploaded.getvalue()
            b64 = base64.b64encode(img_bytes).decode()
            prompt = "Is P&ID ko dekh ke Flow batao aur Line List banao. Format aisa do: Line No | From-To | Size | Service | Flow. Har line alag line me."
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={api_key}"
            payload = {"contents":[{"parts":[{"text":prompt},{"inline_data":{"mime_type":"image/jpeg","data":b64}}]}]}
            r = requests.post(url, json=payload)
            try:
                text = r.json()["candidates"][0]["content"]["parts"][0]["text"]
                st.success("Flow Mil Gaya!")
                st.write(text)
                # Auto Line List me add karne ke liye text save karo
                st.session_state.last_flow = text
            except Exception as e:
                st.error(f"Error: {r.text[:500]}")

# --- 2. LINE LIST ME ADD KARO ---
st.divider()
st.write("## 2. LINE LIST ME ADD KARO")

with st.form("line_form"):
    c1, c2, c3, c4 = st.columns(4)
    line_no = c1.text_input("Line No", "100-RTL-0103")
    from_to = c2.text_input("From - To", "CR-01 to HE-01")
    size = c3.text_input("Size", '4"')
    service = c4.text_input("Service", "Crude")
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
