import streamlit as st
import requests, base64, io
import pandas as pd
from PIL import Image

st.set_page_config(page_title="Piping Document Software - Aditya", layout="wide", page_icon="🏭")

st.markdown("""
<style>
    .stApp { background: #000000 !important; }
    .main { background: #000000 !important; }
    [data-testid="stHeader"] { background: #000000 !important; }
    .block-container { padding-top: 35px !important; max-width: 100% !important; }
    h1 { color: white !important; text-align: center !important; font-size: 40px !important; font-weight: 900 !important; line-height: 1.3 !important; margin-top: 15px !important; margin-bottom: 8px !important; padding: 10px 5px !important; white-space: normal !important; word-break: break-word !important; }
    h2, h3 { color: #FFD700 !important; font-weight: 900 !important; }
    p, label, span { color: #FFFFFF !important; font-weight: 600 !important; }
    hr { border: 1px solid #222222 !important; }
    div[data-testid="stTabs"] { background: #0A0A0A !important; padding: 12px !important; border-radius: 18px !important; border: 1px solid #222222 !important; }
    div[data-testid="stTabs"] button { background: #111111 !important; color: #CCCCCC !important; font-size: 17px !important; font-weight: 800 !important; border-radius: 12px !important; padding: 12px 16px !important; text-transform: uppercase; border: 1px solid #222222 !important; }
    div[data-testid="stTabs"] button:hover { background: #1A1A1A !important; color: white !important; border-color: #00E5FF !important; }
    div[data-testid="stTabs"] button[aria-selected="true"] { background: #FFFFFF !important; color: black !important; font-weight: 900 !important; border: none !important; }
    div[data-testid="stTabs"] button[aria-selected="true"] * { color: black !important; }
    .stButton > button { background: #FFFFFF !important; background-color: #FFFFFF !important; color: #000000 !important; font-size: 19px !important; font-weight: 900 !important; border-radius: 16px !important; height: 58px !important; border: 2px solid #FFFFFF !important; box-shadow: 0 0 15px rgba(255,255,255,0.35) !important; white-space: normal !important; }
    .stButton > button * { color: #000000 !important; font-weight: 900 !important; }
    .stButton > button p { color: #000000 !important; }
    .stButton > button span { color: #000000 !important; }
    .stButton > button:hover { background: #FFFFFF !important; background-color: #FFFFFF !important; }
    .stButton > button:hover * { color: #000000 !important; }
    div[data-testid="stDownloadButton"] > button { background: #FFFFFF !important; background-color: #FFFFFF !important; color: #000000 !important; font-weight: 900 !important; border-radius: 12px !important; border: 2px solid #FFFFFF !important; }
    div[data-testid="stDownloadButton"] > button * { color: #000000 !important; }
    div[data-testid="stFileUploader"] button { background: #FFFFFF !important; background-color: #FFFFFF !important; color: #000000 !important; border-radius: 10px !important; font-weight: 900 !important; border: none !important; }
    div[data-testid="stFileUploader"] button * { color: #000000 !important; }
    input[type="password"], input[type="text"] { background: #111111 !important; color: white !important; border: 1px solid #333333 !important; border-radius: 12px !important; }
    div[data-testid="stFileUploader"] { background: #0A0A0A !important; border-radius: 18px !important; padding: 16px !important; border: 2px dashed #00E5FF !important; }
    div[data-testid="stFileUploader"] * { color: white !important; font-weight: 700 !important; }
    div[data-testid="stFileUploader"] section { background: #111111 !important; border-radius: 12px !important; }
    div[data-testid="stFileUploader"] section button { background: #FFFFFF !important; color: #000000 !important; }
    div[data-testid="stFileUploader"] section button * { color: #000000 !important; }
    .stDataFrame { background: white; border-radius: 16px; overflow: hidden; border: 1px solid #222222; }
    .stDataFrame * { color: black !important; }
    div[data-testid="stAlert"] { background: #111111 !important; border: 1px solid #333333 !important; border-radius: 14px !important; }
    div[data-testid="stAlert"] * { color: white !important; }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<h1 style="text-align:center; font-size:42px; font-weight:900; line-height:1.2; color:white;">
🏭 PIPING DOCUMENT<br>SOFTWARE
<br>
<span style="background:#FFD700; color:#000000; padding:6px 22px; border-radius:12px; font-size:38px; font-weight:900; display:inline-block; margin-top:10px; box-shadow:0 0 20px rgba(255,215,0,0.6);">BY ADITYA</span>
</h1>
""", unsafe_allow_html=True)
st.markdown("<p style='text-align:center; color:#FFD700; font-size:19px;'><b>Smart P&ID - Flow, Line List, Equipment List, Valve List, ISO Checking & Instrument List | Made for Engineers</b></p>", unsafe_allow_html=True)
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

def clean_text(t):
    if not isinstance(t, str): return t
    return t.replace("**", "").replace("__", "").strip()

def parse_table(text):
    lines = [l.strip() for l in text.split("\n") if l.strip().startswith("|")]
    if len(lines) < 3: return None
    headers = [clean_text(h) for h in lines[0].strip("|").split("|")]
    rows = []
    for l in lines[2:]:
        vals = [clean_text(v) for v in l.strip("|").split("|")]
        if len(vals) == len(headers): rows.append(vals)
    if not rows: return None
    return pd.DataFrame(rows, columns=headers)

if "result_text" not in st.session_state: st.session_state.result_text = ""
if "flow_text" not in st.session_state: st.session_state.flow_text = ""
if "equip_text" not in st.session_state: st.session_state.equip_text = ""
if "valve_text" not in st.session_state: st.session_state.valve_text = ""
if "iso_text" not in st.session_state: st.session_state.iso_text = ""
if "inst_text" not in st.session_state: st.session_state.inst_text = ""

tab_flow, tab_line, tab_equip, tab_valve, tab_iso, tab_inst = st.tabs(["🌊  FLOW", "📋  LINE LIST", "⚙️  EQUIPMENT LIST", "🔧  VALVE LIST", "📐  ISO CHECKING", "🎛️  INSTRUMENT LIST"])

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
                flow_prompt = "Look at this P&ID and explain step-by-step FLOW in simple English. Do NOT use ** stars. Where does it start, which Equipment does it pass through, where does it end."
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
                            st.session_state.flow_text = clean_text(r.json()["candidates"][0]["content"]["parts"][0]["text"])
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
                prompt = "Extract complete Line List from this P&ID in a MARKDOWN TABLE with 15 columns: Line Number, Fluid / Service, Line Size (NPS), Piping Material Class, From-To Equipment, Design Pressure, Design Temperature, Operating Pressure, Operating Temperature, Corrosion Allowance, Insulation Type and Thickness, Heat Tracing, Hydrotest Pressure, NDE Requirements, Pipe Schedule, Remarks. IMPORTANT: Do NOT use ** stars anywhere. Write plain text only. If no Data Sheet, write '-' in Pressure and Temperature."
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
            st.write(clean_text(st.session_state.result_text))

with tab_equip:
    st.write("### ⚙️ STEP 1: Upload P&ID")
    equip_pid_file = st.file_uploader("Insert P&ID Here For Equipment List", type=["jpg","png","jpeg","pdf"], key="equip_pid")
    if equip_pid_file:
        st.success("✅ P&ID Received For Equipment List!")
    st.write("### 📄 STEP 2: Upload Equipment Data Sheet (Optional)")
    st.write("For Design Pressure, Design Temperature, Operating Pressure, Operating Temperature, MOC, Capacity & All Equipment Data")
    equip_ds_file = st.file_uploader("Upload Equipment Data Sheet - Optional", type=["jpg","png","jpeg","pdf","csv","xlsx"], key="equip_ds")
    if equip_ds_file:
        st.success("✅ Equipment Data Sheet Received!")
    if st.button("⚙️ SHOW EQUIPMENT LIST", use_container_width=True):
        if not api_key:
            st.error("Please Enter API Key First")
        elif not equip_pid_file:
            st.warning("Please Upload P&ID In The Above Box First")
        else:
            with st.spinner("Extracting Equipment List..."):
                equip_prompt = "Extract complete EQUIPMENT LIST from this P&ID + Equipment Data Sheet in a MARKDOWN TABLE with columns: Sr No, Equipment Tag No, Equipment Name / Type, Service / Fluid, Design Pressure, Design Temperature, Operating Pressure, Operating Temperature, Material of Construction (MOC), Capacity / Size, Remarks. IMPORTANT: Do NOT use ** stars. Do NOT invent tags. Only copy exact tag as written. If not visible write Not Visible. Use Equipment Data Sheet for Design Pressure, Design Temperature and all data. If no Data Sheet, take values from P&ID or write '-'."
                parts = [{"text": equip_prompt}]
                for f in [equip_pid_file, equip_ds_file]:
                    if f:
                        b64, mime = compress_image(f)
                        parts.append({"inline_data": {"mime_type": mime, "data": b64}})
                models = ["gemini-3.6-flash", "gemini-3.8-flash", "gemini-3.5-flash-lite"]
                done = False
                for model in models:
                    try:
                        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
                        r = requests.post(url, json={"contents": [{"parts": parts}]}, timeout=120)
                        if r.status_code == 200:
                            st.session_state.equip_text = r.json()["candidates"][0]["content"]["parts"][0]["text"]
                            st.success(f"🎉 Equipment List Found! Model: {model}")
                            done = True
                            break
                        else:
                            st.warning(f"{model} Failed Code: {r.status_code} - Trying Next...")
                    except:
                        st.warning(f"{model} Timed Out, Trying Next...")
                if not done:
                    st.error("Gemini Is Busy. Please Wait 2 Minutes And Try Again.")
    if st.session_state.equip_text:
        st.write("### ⚙️ RESULT - EQUIPMENT LIST")
        df2 = parse_table(st.session_state.equip_text)
        if df2 is not None:
            st.dataframe(df2, use_container_width=True)
            st.write(f"Total Equipment: {len(df2)}")
            st.download_button("📥 DOWNLOAD EQUIPMENT EXCEL", data=df2.to_csv(index=False).encode(), file_name="Aditya_Equipment_List.csv", mime="text/csv")
        else:
            st.write(clean_text(st.session_state.equip_text))

with tab_valve:
    st.write("### 🔧 STEP 1: Upload P&ID")
    valve_pid_file = st.file_uploader("Insert P&ID Here For Valve List", type=["jpg","png","jpeg","pdf"], key="valve_pid")
    if valve_pid_file:
        st.success("✅ P&ID Received For Valve List!")
    st.write("### 📄 STEP 2: Upload Valve Data Sheet (Optional)")
    st.write("For Design Pressure, Design Temperature, Valve Type, Size, Rating, MOC & All Valve Data")
    valve_ds_file = st.file_uploader("Upload Valve Data Sheet - Optional", type=["jpg","png","jpeg","pdf","csv","xlsx"], key="valve_ds")
    if valve_ds_file:
        st.success("✅ Valve Data Sheet Received!")
    if st.button("🔧 SHOW VALVE LIST", use_container_width=True):
        if not api_key:
            st.error("Please Enter API Key First")
        elif not valve_pid_file:
            st.warning("Please Upload P&ID In The Above Box First")
        else:
            with st.spinner("Extracting Valve List..."):
                valve_prompt = "Extract complete VALVE LIST from this P&ID + Valve Data Sheet in a MARKDOWN TABLE with columns: Sr No, Valve Tag No, Valve Type (Gate, Globe, Ball, Check, Butterfly, Control), Line Number, Line Size (NPS), Service / Fluid, Design Pressure, Design Temperature, Operating Pressure, Operating Temperature, Pressure Rating / Class, Material of Construction (MOC), End Connection, Remarks. IMPORTANT: Do NOT use ** stars. Do NOT invent / guess any Valve Tag. Only copy EXACT tag as written in P&ID. If tag is not clearly visible, write Not Visible. Do NOT create tags like V-011-U, V-TCV011-U. Use Valve Data Sheet for Design Pressure, Design Temperature and all data. If no Data Sheet, take values from P&ID or write '-'."
                parts = [{"text": valve_prompt}]
                for f in [valve_pid_file, valve_ds_file]:
                    if f:
                        b64, mime = compress_image(f)
                        parts.append({"inline_data": {"mime_type": mime, "data": b64}})
                models = ["gemini-3.6-flash", "gemini-3.8-flash", "gemini-3.5-flash-lite"]
                done = False
                for model in models:
                    try:
                        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
                        r = requests.post(url, json={"contents": [{"parts": parts}]}, timeout=120)
                        if r.status_code == 200:
                            st.session_state.valve_text = r.json()["candidates"][0]["content"]["parts"][0]["text"]
                            st.success(f"🎉 Valve List Found! Model: {model}")
                            done = True
                            break
                        else:
                            st.warning(f"{model} Failed Code: {r.status_code} - Trying Next...")
                    except:
                        st.warning(f"{model} Timed Out, Trying Next...")
                if not done:
                    st.error("Gemini Is Busy. Please Wait 2 Minutes And Try Again.")
    if st.session_state.valve_text:
        st.write("### 🔧 RESULT - VALVE LIST")
        df3 = parse_table(st.session_state.valve_text)
        if df3 is not None:
            st.dataframe(df3, use_container_width=True)
            st.write(f"Total Valves: {len(df3)}")
            st.download_button("📥 DOWNLOAD VALVE EXCEL", data=df3.to_csv(index=False).encode(), file_name="Aditya_Valve_List.csv", mime="text/csv")
        else:
            st.write(clean_text(st.session_state.valve_text))

with tab_iso:
    st.write("### 📐 STEP 1: Upload P&ID")
    iso_pid_file = st.file_uploader("Insert P&ID Here", type=["jpg","png","jpeg","pdf"], key="iso_pid")
    if iso_pid_file:
        st.success("✅ P&ID Received!")
    st.write("### 📐 STEP 2: Upload Isometric Drawing")
    st.write("For Checking - Line Number, Size, Valve, Flow Direction, From-To Equipment")
    iso_drawing_file = st.file_uploader("Insert Isometric Drawing Here", type=["jpg","png","jpeg","pdf"], key="iso_drawing")
    if iso_drawing_file:
        st.success("✅ Isometric Drawing Received!")
    st.write("### 📋 STEP 3: Upload Line List (Optional)")
    st.write("For Confirming Line Number, Line Size, From-To, Design Pressure / Temperature")
    iso_line_file = st.file_uploader("Insert Line List Here - Optional", type=["jpg","png","jpeg","pdf","csv","xlsx"], key="iso_line")
    if iso_line_file:
        st.success("✅ Line List Received!")
    st.write("### 🔧 STEP 4: Upload Valve List (Optional)")
    st.write("For Confirming Valve Tag, Valve Type, Valve Size, Rating - Missing / Extra Valve Check")
    iso_valve_file = st.file_uploader("Insert Valve List Here - Optional", type=["jpg","png","jpeg","pdf","csv","xlsx"], key="iso_valve")
    if iso_valve_file:
        st.success("✅ Valve List Received!")
    if st.button("📐 CHECK ISO vs P&ID", use_container_width=True):
        if not api_key:
            st.error("Please Enter API Key First")
        elif not iso_pid_file:
            st.warning("Please Upload P&ID First")
        elif not iso_drawing_file:
            st.warning("Please Upload Isometric Drawing In STEP 2 First")
        else:
            with st.spinner("Checking ISO vs P&ID + Line List + Valve List... Please Wait..."):
                iso_prompt = "You are a Piping Checker. FIRST image is P&ID, SECOND image is Isometric Drawing, THIRD image/file is Line List (if given), FOURTH image/file is Valve List (if given). Compare all and give ISO CHECKING REPORT in a MARKDOWN TABLE with columns: Sr No, Line Number, Check Point (Line Size, From-To Equipment, Valve, Flow Direction, Flange / Fitting), As Per P&ID / Line List / Valve List, As Per Isometric, Status (OK / MISMATCH / MISSING), Remarks / Action Required. IMPORTANT: Do NOT use ** stars. Do NOT invent data. Only compare what is clearly visible. If not visible, write Not Visible. Check carefully: 1. Line Number same hai ya nahi - Use Line List to confirm, 2. Line Size same hai ya nahi - Use Line List to confirm, 3. Valve same hai ya Iso me missing / extra hai - Use Valve List to confirm, 4. Flow Direction sahi hai ya ulta hai, 5. From-To Equipment same hai ya nahi. At end give Summary: Total Checks, Total OK, Total MISMATCH, Total MISSING."
                parts = [{"text": iso_prompt}]
                for f in [iso_pid_file, iso_drawing_file, iso_line_file, iso_valve_file]:
                    if f:
                        b64, mime = compress_image(f)
                        parts.append({"inline_data": {"mime_type": mime, "data": b64}})
                models = ["gemini-3.6-flash", "gemini-3.8-flash", "gemini-3.5-flash-lite"]
                done = False
                for model in models:
                    try:
                        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
                        r = requests.post(url, json={"contents": [{"parts": parts}]}, timeout=120)
                        if r.status_code == 200:
                            st.session_state.iso_text = r.json()["candidates"][0]["content"]["parts"][0]["text"]
                            st.success(f"🎉 ISO Checking Done! Model: {model}")
                            done = True
                            break
                        else:
                            st.warning(f"{model} Failed Code: {r.status_code} - Trying Next...")
                    except:
                        st.warning(f"{model} Timed Out, Trying Next...")
                if not done:
                    st.error("Gemini Is Busy. Please Wait 2 Minutes And Try Again.")
    if st.session_state.iso_text:
        st.write("### 📐 RESULT - ISO CHECKING REPORT")
        df4 = parse_table(st.session_state.iso_text)
        if df4 is not None:
            st.dataframe(df4, use_container_width=True)
            st.write(f"Total Checks: {len(df4)}")
            st.download_button("📥 DOWNLOAD ISO CHECKING EXCEL", data=df4.to_csv(index=False).encode(), file_name="Aditya_ISO_Checking.csv", mime="text/csv")
        else:
            st.write(clean_text(st.session_state.iso_text))

# ---------- TAB 6 - INSTRUMENT LIST - NEW LAST ----------
with tab_inst:
    st.write("### 🎛️ STEP 1: Upload P&ID")
    inst_pid_file = st.file_uploader("Insert P&ID Here For Instrument List", type=["jpg","png","jpeg","pdf"], key="inst_pid")
    if inst_pid_file:
        st.success("✅ P&ID Received For Instrument List!")
    st.write("### 📄 STEP 2: Upload Instrument Data Sheet (Optional)")
    st.write("For Range, Set Point, Accuracy, MOC, Power Supply & All Instrument Data")
    inst_ds_file = st.file_uploader("Upload Instrument Data Sheet - Optional", type=["jpg","png","jpeg","pdf","csv","xlsx"], key="inst_ds")
    if inst_ds_file:
        st.success("✅ Instrument Data Sheet Received!")
    if st.button("🎛️ SHOW INSTRUMENT LIST", use_container_width=True):
        if not api_key:
            st.error("Please Enter API Key First")
        elif not inst_pid_file:
            st.warning("Please Upload P&ID In The Above Box First")
        else:
            with st.spinner("Extracting Instrument List..."):
                inst_prompt = "Extract complete INSTRUMENT LIST from this P&ID + Instrument Data Sheet in a MARKDOWN TABLE with columns: Sr No, Instrument Tag No, Instrument Type (Pressure Transmitter, Temperature Transmitter, Flow Transmitter, Level Transmitter, Pressure Gauge, Temperature Gauge, Control Valve, Safety Valve, Switch, Indicator), Service / Fluid, Line Number / Equipment Tag, Range, Set Point / Alarm, Accuracy, Material of Construction (MOC), Power Supply, Remarks. IMPORTANT: Do NOT use ** stars. Do NOT invent / guess any Instrument Tag. Only copy EXACT tag as written in P&ID like PT-101, TT-102, FT-103, LT-104, PIC-105. If tag is not clearly visible, write Not Visible. Use Instrument Data Sheet for Range, Set Point and all data. If no Data Sheet, take values from P&ID or write '-'."
                parts = [{"text": inst_prompt}]
                for f in [inst_pid_file, inst_ds_file]:
                    if f:
                        b64, mime = compress_image(f)
                        parts.append({"inline_data": {"mime_type": mime, "data": b64}})
                models = ["gemini-3.6-flash", "gemini-3.8-flash", "gemini-3.5-flash-lite"]
                done = False
                for model in models:
                    try:
                        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
                        r = requests.post(url, json={"contents": [{"parts": parts}]}, timeout=120)
                        if r.status_code == 200:
                            st.session_state.inst_text = r.json()["candidates"][0]["content"]["parts"][0]["text"]
                            st.success(f"🎉 Instrument List Found! Model: {model}")
                            done = True
                            break
                        else:
                            st.warning(f"{model} Failed Code: {r.status_code} - Trying Next...")
                    except:
                        st.warning(f"{model} Timed Out, Trying Next...")
                if not done:
                    st.error("Gemini Is Busy. Please Wait 2 Minutes And Try Again.")
    if st.session_state.inst_text:
        st.write("### 🎛️ RESULT - INSTRUMENT LIST")
        df5 = parse_table(st.session_state.inst_text)
        if df5 is not None:
            st.dataframe(df5, use_container_width=True)
            st.write(f"Total Instruments: {len(df5)}")
            st.download_button("📥 DOWNLOAD INSTRUMENT EXCEL", data=df5.to_csv(index=False).encode(), file_name="Aditya_Instrument_List.csv", mime="text/csv")
        else:
            st.write(clean_text(st.session_state.inst_text))

st.markdown("---")
st.markdown("<p style='text-align:center; color:#888888;'>Made with ❤️ by <b style='color:white;'>ADITYA</b> | PIPING DOCUMENT SOFTWARE</p>", unsafe_allow_html=True)
