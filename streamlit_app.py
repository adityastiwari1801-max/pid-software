import streamlit as st
import requests, base64, io
import pandas as pd
from PIL import Image

st.set_page_config(page_title="PID Software - Aditya", layout="wide", page_icon="🏭")

# ============ UI - BLACK UPLOAD BOX - ENGLISH ONLY ============
st.markdown("""
<style>
    .main { background: linear-gradient(180deg, #0F2027 0%, #203A43 50%, #2C5364 100%); }
    .stApp { background: linear-gradient(135deg, #0f2027, #203a43, #2c5364); }
    h1 { color: white !important; text-align: center; font-size: 42px !important; text-shadow: 2px 2px 10px #00E5FF; }
    h3, h2 { color: #FFD700 !important; }
    p, label { color: white !important; }
    div[data-testid="stTabs"] button { background: #FF6B35 !important; color: white !important; font-size: 20px !important; font-weight: bold !important; border-radius: 12px !important; padding: 10px 30px !important; }
    div[data-testid="stTabs"] button[aria-selected="true"] { background: linear-gradient(90deg, #00C9FF, #92FE9D) !important; color: black !important; }
    .stButton > button { background: linear-gradient(90deg, #FF512F, #F09819) !important; color: white !important; font-size: 18px !important; font-weight: bold !important; border-radius: 15px !important; height: 55px !important; border: none !important; box-shadow: 0 5px 15px rgba(255,81,47,0.5); }
    .stButton > button:hover { transform: scale(1.02); }
    /* INSERT BOX - BLACK */
    div[data-testid="stFileUploader"] { background: #000000 !important; border-radius: 15px; padding: 15px; border: 3px dashed #00E5FF !important; }
    div[data-testid="stFileUploader"] * { color: white !important; }
    div[data-testid="stFileUploader"] section { background: #111111 !important; }
    .stDataFrame { background: white; border-radius: 15px; }
    .stSuccess { background: #00C853 !important; color: white !important; border-radius: 10px; }
</style>
""", unsafe_allow_html=True)

st.markdown("<h1>🏭 PID SOFTWARE - ADITYA 🔥</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align:center; color:#FFD700; font-size:20px;'><b>Smart P&ID - Flow & Line List Generator | Made for Engineers</b></p>", unsafe_allow_html=True)
st.markdown("---")

st.write("### 🔑 Enter API Key")
user_key = st.text_input("Paste Your Gemini API Key Here", type="password")
api_key = user_key or st.secrets.get("GEMINI_API_KEY", "")
if api_key:
    st.success("✅ Key Ready - Let's Start")
else:
    st.warning("⚠️ Please Enter Key")

if api_key and st.button("🔍 Check - Which Model Is Available For My Key?"):
    try:
        r = requests.get(f"https://generativelanguage.googleapis.com/v1beta/models?key={api_key}&pageSize=100", timeout=30)
        names = [m["name"].replace("models/","") for m in r.json().get("models",[])]
        flash = [n for n in names if "flash" in n.lower()]
        st.write("Available Flash Models For Your Key:")
        st.write(flash)
    except Exception as e:
        st.error(f"Check Failed: {e}")

def compress_image(file):
    try:
        img = Image.open(file)
        img.thumbnail((1200, 1200))
        buf = io.BytesIO()
        img.convert("RGB").save(buf, format="JPEG", quality=75)
        return base64.b64encode(buf.getvalue()).decode(), "image/jpeg"
    except:
        file.seek(0)
        return base64.b64encode(file.read()).decode(), file.type or "application/pdf"

def parse_table(text):
    lines = [l.strip() for l in text.split("\n") if l.strip().startswith("|")]
    if len(lines) < 3: return None
    headers = [h.strip() for h in lines[0].strip("|").split("|")]
    rows = []
    for l in lines[2:]:
        vals = [v.strip() for v in l.strip("|").split("|")]
        if len(vals) == len(headers): rows.append(vals)
    if not rows: return None
    return pd.DataFrame(rows, columns=headers)

if "result_text" not in st.session_state: st.session_state.result_text = ""
if "flow_text" not in st.session_state: st.session_state.flow_text = ""

# ============ 2 TABS ============
tab_flow, tab_line = st.tabs(["🌊  FLOW", "📋  LINE LIST"])

# ---------- TAB 1 - FLOW ----------
with tab_flow:
    st.write("### 🌊 Upload P&ID For Flow")
    flow_pid_file = st.file_uploader("Insert P&ID Here For Flow", type=["jpg","png","jpeg","pdf"], key="flow_pid")
    if flow_pid_file:
        st.success("✅ P&ID Received For Flow!")

    if st.button("🚀 SHOW FLOW", use_container_width=True):
        if not api_key:
            st.error("Please Enter API Key First")
        elif not flow_pid_file:
            st.warning("Please Upload P&ID In The Above Box First")
        else:
            with st.spinner("Extracting Flow..."):
                flow_prompt = "Look at this P&ID and explain step-by-step FLOW in simple English. Where does it start, which Equipment does it pass through, where does it end. Explain each equipment in a separate line."
                parts = [{"text": flow_prompt}]
                b64, mime = compress_image(flow_pid_file)
                parts.append({"inline_data": {"mime_type": mime, "data": b64}})
                models = ["gemini-3.6-flash", "gemini-3.8-flash", "gemini-3.5-flash-lite"]
                done = False
                for model in models:
                    try:
                        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
                        r = requests.post(url, json={"contents": [{"parts": parts}]}, timeout=120)
                        if r.status_code == 200:
                            st.session_state.flow_text = r.json()["candidates"][0]["content"]["parts"][0]["text"]
                            st.success(f"🎉 Flow Found! Model: {model}")
                            done = True
                            break
                        else:
                            st.warning(f"{model} Failed Code: {r.status_code} - Trying Next...")
                    except:
                        st.warning(f"{model} Timed Out, Trying Next...")
                if not done:
                    st.error("Gemini Is Busy. Please Wait 2 Minutes And Try Again.")

    if st.session_state.flow_text:
        st.write("### 🌊 FLOW - From Start To End")
        st.info(st.session_state.flow_text)

# ---------- TAB 2 - LINE LIST - LOCKED ----------
with tab_line:
    st.write("### 📋 STEP 1: Upload P&ID")
    pid_file = st.file_uploader("Upload P&ID Photo / PDF", type=["jpg","png","jpeg","pdf"], key="pid")
    st.write("### 📄 STEP 2: Upload Process Data Sheet (Optional)")
    datasheet_file = st.file_uploader("Upload Process Data Sheet - Optional", type=["jpg","png","jpeg","pdf","csv","xlsx"], key="ds")

    if st.button("⚡ Generate"):
        if not api_key:
            st.error("Please Enter API Key First")
        elif not pid_file:
            st.warning("Please Upload P&ID First")
        else:
            with st.spinner("Generating..."):
                prompt = "Extract complete Line List from this P&ID in a MARKDOWN TABLE with 15 columns: Line Number, Fluid / Service, Line Size (NPS), Piping Material Class, From-To Equipment, Design Pressure, Design Temperature, Operating Pressure, Operating Temperature, Corrosion Allowance, Insulation Type and Thickness, Heat Tracing, Hydrotest Pressure, NDE Requirements, Pipe Schedule, Remarks. If no Data Sheet, write '-' in Pressure and Temperature."
                parts = [{"text": prompt}]
                for f in [pid_file, datasheet_file]:
                    if f:
                        b64, mime = compress_image(f)
                        parts.append({"inline_data": {"mime_type": mime, "data": b64}})
                models = ["gemini-3.8-flash", "gemini-3.5-flash-lite", "gemini-3.6-flash"]
                done = False
                for model in models:
                    try:
                        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
                        r = requests.post(url, json={"contents": [{"parts": parts}]}, timeout=120)
                        if r.status_code == 200:
                            st.session_state.result_text = r.json()["candidates"][0]["content"]["parts"][0]["text"]
                            st.success(f"✅ Completed! Model: {model}")
                            done = True
                            break
                        else:
                            st.warning(f"{model} Failed Code: {r.status_code} - Trying Next...")
                    except:
                        st.warning(f"{model} Timed Out, Trying Next...")
                if not done:
                    st.error("Gemini Is Busy. Please Wait 2 Minutes And Try Again.")

    if st.session_state.result_text:
        st.write("### 📋 RESULT - LINE LIST")
        df = parse_table(st.session_state.result_text)
        if df is not None:
            st.dataframe(df, use_container_width=True)
            st.write(f"Total Lines: {len(df)}")
            st.download_button("📥 DOWNLOAD EXCEL", data=df.to_csv(index=False).encode(), file_name="Aditya_Line_List.csv", mime="text/csv")
        else:
            st.write(st.session_state.result_text)

st.markdown("---")
st.markdown("<p style='text-align:center; color:white;'>Made with ❤️ by <b>ADITYA</b> | PID SOFTWARE</p>", unsafe_allow_html=True)
