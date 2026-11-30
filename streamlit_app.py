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
    st.write("📸 Please Provide Clear HD Image - Blurry Photo Se Sahi Flow Nahi Aayega")
    flow_pid_file = st.file_uploader("Insert P&ID Here For Flow", type=["jpg","png","jpeg","pdf"], key="flow_pid")
    if flow_pid_file:
        st.success("✅ P&ID Received For Flow!")
    st.write("### ➕ Additional Images (Optional) - Agar 2-3 P&ID Hai To Yaha Dale")
    st.write("📸 Please Provide Clear HD Image")
    flow_additional = st.file_uploader("Add Additional P&ID Images Here - P&ID 2, P&ID 3", type=["jpg","png","jpeg","pdf"], key="flow_additional", accept_multiple_files=True)
    if flow_additional:
        st.success(f"✅ {len(flow_additional)} Additional P&ID Received! Har P&ID Ka Flow Alag-Alag Aayega.")
    if st.button("🚀 SHOW FLOW", use_container_width=True):
        if not api_key:
            st.error("Please Enter API Key First")
        elif not flow_pid_file:
            st.warning("Please Upload P&ID In The Above Box First")
        else:
            with st.spinner("Extracting Flow..."):
                flow_prompt = "Look at these P&ID images and explain step-by-step FLOW in simple English. Do NOT use ** stars. If there are multiple P&IDs, give SEPARATE FLOW for each - Like P&ID 1 ka Flow, P&ID 2 ka Flow, P&ID 3 ka Flow. Do NOT mix them. Where does it start, which Equipment does it pass through, where does it end."
                parts = [{"text": flow_prompt}]
                b64, mime = compress_image(flow_pid_file)
                parts.append({"inline_data": {"mime_type": mime, "data": b64}})
                if flow_additional:
                    for f in flow_additional:
                        b642, mime2 = compress_image(f)
                        parts.append({"inline_data": {"mime_type": mime2, "data": b642}})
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

# ===== LINE LIST - UPDATED WITH MASS CALCULATION FORMULA =====
with tab_line:
    st.write("### 📋 STEP 1: Upload P&ID")
    st.write("📸 Please Provide Clear HD Image - Blurry Photo Se Sahi Line List Nahi Aayega")
    pid_file = st.file_uploader("Upload P&ID Photo / PDF", type=["jpg","png","jpeg","pdf"], key="pid")
    st.write("### 📄 STEP 2: Upload Mass Calculation Data Sheet")
    st.write("Isse Mass Flow, Fluid, Operating Pressure / Temp lega. Jo nahi hoga wo Formula se Calculate karega.")
    st.write("📸 Please Provide Clear HD Image")
    datasheet_file = st.file_uploader("Upload Mass Calculation Data Sheet", type=["jpg","png","jpeg","pdf","csv","xlsx"], key="ds")
    if datasheet_file:
        st.success("✅ Mass Calculation Data Sheet Received!")
    st.write("### ➕ Additional Images (Optional) - Agar 2-3 P&ID Hai To Yaha Dale")
    st.write("📸 Please Provide Clear HD Image")
    line_additional = st.file_uploader("Add Additional P&ID Images Here - P&ID 2, P&ID 3", type=["jpg","png","jpeg","pdf"], key="line_additional", accept_multiple_files=True)
    if line_additional:
        st.success(f"✅ {len(line_additional)} Additional P&ID Received!")
    if st.button("⚡ Generate"):
        if not api_key:
            st.error("Please Enter API Key First")
        elif not pid_file:
            st.warning("Please Upload P&ID First")
        else:
            with st.spinner("Generating Line List with Mass Calculation..."):
                prompt = """You are a Piping Engineer. Extract complete Line List from P&ID + Mass Calculation Data Sheet in MARKDOWN TABLE with 16 columns: Line Number, Fluid / Service, Line Size (NPS), Piping Material Class, From-To Equipment, Design Pressure, Design Temperature, Operating Pressure, Operating Temperature, Corrosion Allowance, Insulation Type and Thickness, Heat Tracing, Hydrotest Pressure, NDE Requirements, Pipe Schedule, Remarks.

                IMPORTANT - MASS CALCULATION FORMULA - DO NOT WRITE '-' :
                1. Do NOT use ** stars. Plain text only.
                2. FIRST read Mass Calculation Data Sheet. Take Mass Flow (kg/hr), Fluid Name, Operating Pressure, Operating Temperature from it.
                3. IF Pressure / Temp / Line Size is MISSING, DO NOT write '-'. CALCULATE with this formula and write in Remarks how you calculated:
                   - Density (rho): Water / CWS = 1000, Toluene = 867, Benzoic Acid = 1270, Steam = 5 to 10 as per pressure, Air / Gas = 1.2 kg/m3. If unknown use 1000.
                   - Volumetric Flow Q (m3/s) = Mass Flow (kg/hr) / (rho x 3600)
                   - Velocity V: Liquid = 1.5 m/s, Steam / Vapour = 20 m/s, Gas = 15 m/s, Gravity / Drain = 0.8 m/s
                   - Diameter D (m) = sqrt(4 x Q / (3.14 x V)). Convert to inch. Select NEAREST Standard NPS: 0.5, 0.75, 1, 1.5, 2, 3, 4, 6, 8, 10 inch.
                   - Design Pressure = Operating Pressure x 1.1 + 2 bar. If Operating missing, take 10 bar as base.
                   - Design Temperature = Operating Temperature + 20 Deg C. If Operating Temp missing, take 150 Deg C as base.
                   - Hydrotest Pressure = 1.5 x Design Pressure.
                4. In Remarks column write: 'Taken from Mass Sheet' OR 'Calculated from Mass Flow 5000 kg/hr, Velocity 1.5 m/s' - so Manager knows source.
                5. If multiple P&IDs, give SEPARATE Line List for each. Do NOT mix.
                6. Do NOT invent Line Number. Only copy exact Line Number from P&ID.
                """
                parts = [{"text": prompt}]
                for f in [pid_file, datasheet_file]:
                    if f:
                        b64, mime = compress_image(f)
                        parts.append({"inline_data": {"mime_type": mime, "data": b64}})
                if line_additional:
                    for f in line_additional:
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
    st.write("📸 Please Provide Clear HD Image")
    equip_pid_file = st.file_uploader("Insert P&ID Here For Equipment List", type=["jpg","png","jpeg","pdf"], key="equip_pid")
    if equip_pid_file:
        st.success("✅ P&ID Received For Equipment List!")
    st.write("### 📄 STEP 2: Upload Equipment Data Sheet (Optional)")
    st.write("For Design Pressure, Design Temperature, Operating Pressure, Operating Temperature, MOC, Capacity & All Equipment Data")
    st.write("📸 Please Provide Clear HD Image")
    equip_ds_file = st.file_uploader("Upload Equipment Data Sheet - Optional", type=["jpg","png","jpeg","pdf","csv","xlsx"], key="equip_ds")
    if equip_ds_file:
        st.success("✅ Equipment Data Sheet Received!")
    st.write("### ➕ Additional Images (Optional) - Agar 2-3 P&ID Hai To Yaha Dale")
    st.write("📸 Please Provide Clear HD Image")
    equip_additional = st.file_uploader("Add Additional P&ID Images Here - P&ID 2, P&ID 3", type=["jpg","png","jpeg","pdf"], key="equip_additional", accept_multiple_files=True)
    if equip_additional:
        st.success(f"✅ {len(equip_additional)} Additional P&ID Received!")
    if st.button("⚙️ SHOW EQUIPMENT LIST", use_container_width=True):
        if not api_key:
            st.error("Please Enter API Key First")
        elif not equip_pid_file:
            st.warning("Please Upload P&ID In The Above Box First")
        else:
            with st.spinner("Extracting Equipment List..."):
                equip_prompt = "Extract complete EQUIPMENT LIST from this P&ID + Equipment Data Sheet in a MARKDOWN TABLE with columns: Sr No, Equipment Tag No, Equipment Name / Type, Service / Fluid, Design Pressure, Design Temperature, Operating Pressure, Operating Temperature, Material of Construction (MOC), Capacity / Size, Remarks. IMPORTANT: Do NOT use ** stars. Do NOT invent tags. Only copy exact tag as written. If not visible write Not Visible. Use Equipment Data Sheet for Design Pressure, Design Temperature and all data. If no Data Sheet, take values from P&ID or write '-'. If there are multiple P&IDs, give SEPARATE List for each P&ID - Do NOT mix."
                parts = [{"text": equip_prompt}]
                for f in [equip_pid_file, equip_ds_file]:
                    if f:
                        b64, mime = compress_image(f)
                        parts.append({"inline_data": {"mime_type": mime, "data": b64}})
                if equip_additional:
                    for f in equip_additional:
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
    st.write("📸 Please Provide Clear HD Image")
    valve_pid_file = st.file_uploader("Insert P&ID Here For Valve List", type=["jpg","png","jpeg","pdf"], key="valve_pid")
    if valve_pid_file:
        st.success("✅ P&ID Received For Valve List!")
    st.write("### 📄 STEP 2: Upload Valve Data Sheet (Optional)")
    st.write("For Design Pressure, Design Temperature, Valve Type, Size, Rating, MOC & All Valve Data")
    st.write("📸 Please Provide Clear HD Image")
    valve_ds_file = st.file_uploader("Upload Valve Data Sheet - Optional", type=["jpg","png","jpeg","pdf","csv","xlsx"], key="valve_ds")
    if valve_ds_file:
        st.success("✅ Valve Data Sheet Received!")
    st.write("### ➕ Additional Images (Optional) - Agar 2-3 P&ID Hai To Yaha Dale")
    st.write("📸 Please Provide Clear HD Image")
    valve_additional = st.file_uploader("Add Additional P&ID Images Here - P&ID 2, P&ID 3", type=["jpg","png","jpeg","pdf"], key="valve_additional", accept_multiple_files=True)
    if valve_additional:
        st.success(f"✅ {len(valve_additional)} Additional P&ID Received!")
    if st.button("🔧 SHOW VALVE LIST", use_container_width=True):
        if not api_key:
            st.error("Please Enter API Key First")
        elif not valve_pid_file:
            st.warning("Please Upload P&ID In The Above Box First")
        else:
            with st.spinner("Extracting Valve List..."):
                valve_prompt = "Extract complete VALVE LIST from this P&ID + Valve Data Sheet in a MARKDOWN TABLE with columns: Sr No, Valve Tag No, Valve Type, Line Number, Line Size (NPS), Service / Fluid, Design Pressure, Design Temperature, Operating Pressure, Operating Temperature, Pressure Rating / Class, Material of Construction (MOC), End Connection, Remarks. IMPORTANT: Do NOT use ** stars. Do NOT invent / guess any Valve Tag. Only copy EXACT tag as written in P&ID. If tag is not clearly visible, write Not Visible. Do NOT create tags like V-011-U, V-TCV011-U. IMPORTANT - GD MAT LIKHNA: GD / Gland Drain / Any GD related item ko Valve List me MAT DALO, usko SKIP karo. SIRF Universal Valve Tags lo: BV - Ball Valve, GV - Gate Valve, GLV - Globe Valve, BFV - Butterfly Valve, CV - Control Valve, CHV - Check Valve / NRV, PLV - Plug Valve, NDV - Needle Valve. SPECIALIZED ITEM: PSV - Pressure Safety Valve aur PCV - Pressure Control Valve ko bhi lo, par uske Remarks me likho 'Specialized Item Hai'. Use Valve Data Sheet for Design Pressure, Design Temperature and all data. If no Data Sheet, take values from P&ID or write '-'. If there are multiple P&IDs, give SEPARATE List for each P&ID - Do NOT mix."
                parts = [{"text": valve_prompt}]
                for f in [valve_pid_file, valve_ds_file]:
                    if f:
                        b64, mime = compress_image(f)
                        parts.append({"inline_data": {"mime_type": mime, "data": b64}})
                if valve_additional:
                    for f in valve_additional:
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
    st.write("📸 Please Provide Clear HD Image")
    iso_pid_file = st.file_uploader("Insert P&ID Here", type=["jpg","png","jpeg","pdf"], key="iso_pid")
    if iso_pid_file:
        st.success("✅ P&ID Received!")
    st.write("### 📐 STEP 2: Upload Isometric Drawing")
    st.write("For Checking - Line Number, Size, Valve, Flow Direction, From-To Equipment")
    st.write("📸 Please Provide Clear HD Image")
    iso_drawing_file = st.file_uploader("Insert Isometric Drawing Here", type=["jpg","png","jpeg","pdf"], key="iso_drawing")
    if iso_drawing_file:
        st.success("✅ Isometric Drawing Received!")
    st.write("### ➕ Additional Images (Optional) - Agar 2-3 ISO / P&ID Hai To Yaha Dale")
    st.write("📸 Please Provide Clear HD Image")
    iso_additional = st.file_uploader("Add Additional ISO / P&ID Images Here - ISO 2, ISO 3", type=["jpg","png","jpeg","pdf"], key="iso_additional", accept_multiple_files=True)
    if iso_additional:
        st.success(f"✅ {len(iso_additional)} Additional Images Received!")
    st.write("### 📋 STEP 3: Upload Line List (Optional)")
    st.write("For Confirming Line Number, Line Size, From-To, Design Pressure / Temperature")
    st.write("📸 Please Provide Clear HD Image")
    iso_line_file = st.file_uploader("Insert Line List Here - Optional", type=["jpg","png","jpeg","pdf","csv","xlsx"], key="iso_line")
    if iso_line_file:
        st.success("✅ Line List Received!")
    st.write("### 🔧 STEP 4: Upload Valve List (Optional)")
    st.write("For Confirming Valve Tag, Valve Type, Valve Size, Rating - Missing / Extra Valve Check")
    st.write("📸 Please Provide Clear HD Image")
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
                iso_prompt = "You are a Piping Checker. FIRST image is P&ID, SECOND image is Isometric Drawing, THIRD image/file is Line List (if given), FOURTH image/file is Valve List (if given). Compare all and give ISO CHECKING REPORT in a MARKDOWN TABLE with columns: Sr No, Line Number, Check Point (Line Size, From-To Equipment, Valve, Flow Direction, Flange / Fitting), As Per P&ID / Line List / Valve List, As Per Isometric, Status (OK / MISMATCH / MISSING), Remarks / Action Required. IMPORTANT: Do NOT use ** stars. Do NOT invent data. Only compare what is clearly visible. If not visible, write Not Visible. If data is missing, write '-' - Do NOT invent. Check carefully: 1. Line Number same hai ya nahi - Use Line List to confirm, 2. Line Size same hai ya nahi - Use Line List to confirm, 3. Valve same hai ya Iso me missing / extra hai - Use Valve List to confirm, 4. Flow Direction sahi hai ya ulta hai, 5. From-To Equipment same hai ya nahi. IMPORTANT - GD MAT LIKHNA: GD ko Valve mat samajhna, usko SKIP karo. If there are multiple P&IDs / ISOs, give SEPARATE Report for each - P&ID 1 ka ISO Check alag, P&ID 2 ka ISO Check alag. Do NOT mix. At end give Summary: Total Checks, Total OK, Total MISMATCH, Total MISSING."
                parts = [{"text": iso_prompt}]
                for f in [iso_pid_file, iso_drawing_file, iso_line_file, iso_valve_file]:
                    if f:
                        b64, mime = compress_image(f)
                        parts.append({"inline_data": {"mime_type": mime, "data": b64}})
                if iso_additional:
                    for f in iso_additional:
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

with tab_inst:
    st.write("### 🎛️ STEP 1: Upload P&ID")
    st.write("📸 Please Provide Clear HD Image")
    inst_pid_file = st.file_uploader("Insert P&ID Here For Instrument List", type=["jpg","png","jpeg","pdf"], key="inst_pid")
    if inst_pid_file:
        st.success("✅ P&ID Received For Instrument List!")
    st.write("### 📄 STEP 2: Upload Instrument Data Sheet (Optional)")
    st.write("For Range, Set Point, Accuracy, MOC, Power Supply & All Instrument Data")
    st.write("📸 Please Provide Clear HD Image")
    inst_ds_file = st.file_uploader("Upload Instrument Data Sheet - Optional", type=["jpg","png","jpeg","pdf","csv","xlsx"], key="inst_ds")
    if inst_ds_file:
        st.success("✅ Instrument Data Sheet Received!")
    st.write("### ➕ Additional Images (Optional) - Agar 2-3 P&ID Hai To Yaha Dale")
    st.write("📸 Please Provide Clear HD Image")
    inst_additional = st.file_uploader("Add Additional P&ID Images Here - P&ID 2, P&ID 3", type=["jpg","png","jpeg","pdf"], key="inst_additional", accept_multiple_files=True)
    if inst_additional:
        st.success(f"✅ {len(inst_additional)} Additional P&ID Received!")
    if st.button("🎛️ SHOW INSTRUMENT LIST", use_container_width=True):
        if not api_key:
            st.error("Please Enter API Key First")
        elif not inst_pid_file:
            st.warning("Please Upload P&ID In The Above Box First")
        else:
            with st.spinner("Extracting Instrument List..."):
                inst_prompt = "Extract complete INSTRUMENT LIST from this P&ID + Instrument Data Sheet in a MARKDOWN TABLE with columns: Sr No, Instrument Tag No, Instrument Type, Service / Fluid, Line Number / Equipment Tag, Range, Set Point / Alarm, Accuracy, Material of Construction (MOC), Power Supply, Remarks. IMPORTANT: Do NOT use ** stars. Do NOT invent / guess any Instrument Tag. Only copy EXACT tag as written in P&ID like PT-101, TT-102, FT-103, LT-104, PIC-105. If tag is not clearly visible, write Not Visible. IMPORTANT - GD MAT LIKHNA: GD / Gland Drain / Any GD related item ko Instrument List me MAT DALO, usko SKIP karo. SIRF Universal Instrument Tags lo: PT - Pressure Transmitter, TT - Temperature Transmitter, FT - Flow Transmitter, LT - Level Transmitter, PIC - Pressure Indicator Controller, TIC - Temperature Indicator Controller, FIC - Flow Indicator Controller, LIC - Level Indicator Controller, PG - Pressure Gauge, TG - Temperature Gauge, LG - Level Gauge, PS - Pressure Switch, TS - Temperature Switch, FS - Flow Switch, LS - Level Switch. SPECIALIZED ITEM: PSV - Pressure Safety Valve aur PCV - Pressure Control Valve ko bhi lo, par uske Remarks me likho 'Specialized Item Hai'. Use Instrument Data Sheet for Range, Set Point and all data. If no Data Sheet, take values from P&ID or write '-'. If there are multiple P&IDs, give SEPARATE List for each P&ID - Do NOT mix."
                parts = [{"text": inst_prompt}]
                for f in [inst_pid_file, inst_ds_file]:
                    if f:
                        b64, mime = compress_image(f)
                        parts.append({"inline_data": {"mime_type": mime, "data": b64}})
                if inst_additional:
                    for f in inst_additional:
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
