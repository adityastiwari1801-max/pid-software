import streamlit as st
import requests, base64, io
import pandas as pd
from PIL import Image

st.set_page_config(page_title="Piping Document Software - Aditya", layout="wide", page_icon="🏭")

# ===== BLACK PROFESSIONAL UI =====
st.markdown("""
<style>
    .stApp { background: #0F1115 !important; }
    .main { background: #0F1115 !important; }
    [data-testid="stHeader"] { background: #0F1115 !important; border-bottom: 1px solid #23272F !important; }
    .block-container { padding-top: 20px !important; max-width: 1200px !important; }
    h1 { color: #FFFFFF !important; text-align: center !important; font-size: 34px !important; font-weight: 800 !important; line-height: 1.2 !important; }
    h2, h3 { color: #FFFFFF !important; font-weight: 700 !important; font-size: 20px !important; }
    p, label, span { color: #C9D1D9 !important; font-weight: 500 !important; font-size: 15px !important; }
    .top-card { background: #161A21 !important; padding: 25px 20px; border-radius: 12px; border: 1px solid #23272F; text-align: center; }
    .top-card h1 { margin: 0px !important; color: #FFFFFF !important; }
    .top-card p { color: #8B949E !important; margin-top: 8px !important; }
    div[data-testid="stTabs"] { background: #161A21 !important; padding: 10px !important; border-radius: 12px !important; border: 1px solid #23272F !important; }
    div[data-testid="stTabs"] button { background: #1F242D !important; color: #C9D1D9 !important; font-size: 14px !important; font-weight: 700 !important; border-radius: 8px !important; padding: 10px 14px !important; border: 1px solid #23272F !important; }
    div[data-testid="stTabs"] button[aria-selected="true"] { background: #FFFFFF !important; color: #000000 !important; border: none !important; }
    div[data-testid="stTabs"] button[aria-selected="true"] * { color: #000000 !important; }
    .stButton > button { background: #FFFFFF !important; color: #000000 !important; font-size: 15px !important; font-weight: 700 !important; border-radius: 8px !important; height: 48px !important; border: none !important; box-shadow: none !important; }
    .stButton > button * { color: #000000 !important; }
    .stButton > button:hover { background: #E6E6E6 !important; }
    div[data-testid="stDownloadButton"] > button { background: #1F8A70 !important; color: #FFFFFF !important; font-weight: 700 !important; border-radius: 8px !important; border: none !important; }
    div[data-testid="stDownloadButton"] > button * { color: #FFFFFF !important; }
    div[data-testid="stFileUploader"] { background: #161A21 !important; border-radius: 10px !important; padding: 14px !important; border: 1px dashed #3A4150 !important; }
    div[data-testid="stFileUploader"] * { color: #C9D1D9 !important; }
    div[data-testid="stFileUploader"] section { background: #1F242D !important; border-radius: 8px !important; }
    div[data-testid="stFileUploader"] section button { background: #FFFFFF !important; color: #000000 !important; }
    div[data-testid="stFileUploader"] section button * { color: #000000 !important; }
    .stDataFrame { background: white; border-radius: 10px; overflow: hidden; border: 1px solid #23272F; }
    .stDataFrame * { color: #222222 !important; }
    input[type="password"], input[type="text"] { background: #161A21 !important; color: #FFFFFF !important; border: 1px solid #2E3440 !important; border-radius: 8px !important; }
    div[data-testid="stAlert"] { background: #161A21 !important; border: 1px solid #2E3440 !important; border-radius: 10px !important; }
    div[data-testid="stAlert"] * { color: #FFFFFF !important; }
    hr { border: 1px solid #23272F !important; }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="top-card">
    <h1>🏭 PIPING DOCUMENT SOFTWARE</h1>
    <p style="font-size:18px; font-weight:700; color:#FFFFFF !important;">BY ADITYA</p>
    <p>Flow | Line List | Equipment List | Valve List | ISO Checking | Instrument List</p>
    <p style="font-size:13px; color:#8B949E;">Made for Engineers - P&ID se Direct Document</p>
</div>
""", unsafe_allow_html=True)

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

# ===== NEW - RED HIGHLIGHT FOR DASH =====
def highlight_dash(val):
    # Jo cell me sirf - hai ya Not Visible hai, usko Red kar do
    if isinstance(val, str) and val.strip() in ["-", "–", "Not Visible", "NOT VISIBLE", "Not visible", ""]:
        return "background-color: #FF4444; color: white; font-weight: 700;"
    # Agar cell me MISMATCH / MISSING / EXTRA / REJECT likha hai to bhi Red
    if isinstance(val, str) and any(x in val.upper() for x in ["MISMATCH", "MISSING", "EXTRA", "REJECT", "HOLD"]):
        return "background-color: #FF4444; color: white; font-weight: 700;"
    # OK hai to Green
    if isinstance(val, str) and val.strip().upper() == "OK":
        return "background-color: #1F8A70; color: white; font-weight: 700;"
    return ""

def show_table(df):
    # Dash wali cell ko Red highlight karke dikhao
    styled = df.style.applymap(highlight_dash)
    st.dataframe(styled, use_container_width=True)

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
                flow_prompt = "Look at these P&ID images and explain step-by-step FLOW in simple English. Do NOT use ** stars. If there are multiple P&IDs, give SEPARATE FLOW for each - Like P&ID 1 ka Flow, P&ID 2 ka Flow, P&ID 3 ka Flow. Do NOT mix them. Where does it start, which Equipment does it pass through, where does it end. If something is not visible, write - . Do NOT guess."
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

# ===== LINE LIST - NO GUESS, DASH RULE =====
with tab_line:
    st.write("### 📋 STEP 1: Upload P&ID")
    st.write("📸 Please Provide Clear HD Image - Blurry Photo Se Sahi Line List Nahi Aayega")
    pid_file = st.file_uploader("Upload P&ID Photo / PDF", type=["jpg","png","jpeg","pdf"], key="pid")
    st.write("### 📄 STEP 2: Upload Mass Calculation Data Sheet (Optional)")
    st.write("Agar ye doge to hi Line Size + Pressure + Temp Calculate hoga. Agar nahi doge to sirf P&ID wali Line List aayegi.")
    st.write("📸 Please Provide Clear HD Image")
    datasheet_file = st.file_uploader("Upload Mass Calculation Data Sheet - Optional", type=["jpg","png","jpeg","pdf","csv","xlsx"], key="ds")
    if datasheet_file:
        st.success("✅ Mass Calculation Data Sheet Received! Ab Line Size + Pressure + Temp Calculate hoga.")
    else:
        st.info("ℹ️ Mass Sheet nahi diya hai - Sirf P&ID se Line List banegi. Jo nahi dikhega waha - aayega.")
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
            with st.spinner("Generating Line List..."):
                if datasheet_file:
                    prompt = """You are a Piping Engineer. Mass Calculation Data Sheet IS GIVEN. Use it.
                    Extract complete Line List from P&ID + Mass Calculation Data Sheet in MARKDOWN TABLE with 16 columns: Line Number, Fluid / Service, Line Size (NPS), Piping Material Class, From-To Equipment, Design Pressure, Design Temperature, Operating Pressure, Operating Temperature, Corrosion Allowance, Insulation Type and Thickness, Heat Tracing, Hydrotest Pressure, NDE Requirements, Pipe Schedule, Remarks.
                    STRICT NO-GUESS RULE:
                    1. Do NOT use ** stars. Plain text only.
                    2. FIRST read Mass Calculation Data Sheet. Take Mass Flow (kg/hr), Fluid Name, Operating Pressure, Operating Temperature from it.
                    3. CALCULATE ONLY BECAUSE MASS SHEET IS GIVEN:
                       - Density: Water / CWS = 1000, Toluene = 867, Benzoic Acid = 1270, Steam = 5 to 10 as per pressure, Air / Gas = 1.2 kg/m3. If unknown use 1000.
                       - Volumetric Flow Q (m3/s) = Mass Flow (kg/hr) / (rho x 3600)
                       - Velocity V: Liquid = 1.5 m/s, Steam / Vapour = 20 m/s, Gas = 15 m/s, Gravity / Drain = 0.8 m/s
                       - Diameter D (m) = sqrt(4 x Q / (3.14 x V)). Convert to inch. Select NEAREST Standard NPS: 0.5, 0.75, 1, 1.5, 2, 3, 4, 6, 8, 10 inch.
                       - Design Pressure = Operating Pressure x 1.1 + 2 bar.
                       - Design Temperature = Operating Temperature + 20 Deg C.
                       - Hydrotest Pressure = 1.5 x Design Pressure.
                    4. JO NAHI DIKH RAHA WAHA - LIKHO: Agar Material Class / Corrosion Allowance / Insulation / Heat Tracing / NDE / Pipe Schedule P&ID ya Mass Sheet me nahi likha hai, to waha sirf - likho. GUESS MAT MARO. Kabhi bhi CS-150, SS304 jaisa apne man se mat likho.
                    5. In Remarks write: 'Calculated from Mass Sheet - Mass Flow XXX kg/hr' OR if not calculated write '-'
                    6. If multiple P&IDs, give SEPARATE Line List for each. Do NOT mix.
                    7. Do NOT invent Line Number. Only copy exact Line Number from P&ID. If Line Number nahi dikh raha to - likho.
                    """
                else:
                    prompt = """You are a Piping Engineer. ONLY P&ID IS GIVEN. Mass Calculation Data Sheet is NOT GIVEN. DO NOT CALCULATE ANYTHING.
                    Extract complete Line List from ONLY this P&ID in MARKDOWN TABLE with 16 columns: Line Number, Fluid / Service, Line Size (NPS), Piping Material Class, From-To Equipment, Design Pressure, Design Temperature, Operating Pressure, Operating Temperature, Corrosion Allowance, Insulation Type and Thickness, Heat Tracing, Hydrotest Pressure, NDE Requirements, Pipe Schedule, Remarks.
                    STRICT NO-GUESS RULE - FOLLOW 100%:
                    1. Do NOT use ** stars. Plain text only.
                    2. ONLY copy what is CLEARLY WRITTEN in P&ID. Do NOT guess, Do NOT calculate, Do NOT invent.
                    3. JO NAHI DIKH RAHA WAHA SIRF - LIKHO: Agar Line Size / Design Pressure / Design Temp / Operating Pressure / Operating Temp / Hydrotest / Material Class / Schedule / Insulation P&ID me nahi likha hai, to waha sirf - likho. 'Not Visible' mat likho, sirf - likho.
                    4. Kabhi bhi apne man se CS-150, SS304, 10 bar, 150 Deg C mat likho.
                    5. In Remarks write '-' if no info.
                    6. If multiple P&IDs, give SEPARATE Line List for each. Do NOT mix.
                    7. Do NOT invent Line Number. Only copy exact Line Number from P&ID.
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
        st.write("🔴 Red = Data nahi mila, `-` hai - Manually Check Karo")
        df = parse_table(st.session_state.result_text)
        if df is not None:
            show_table(df)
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
                equip_prompt = "Extract complete EQUIPMENT LIST from this P&ID + Equipment Data Sheet in a MARKDOWN TABLE with columns: Sr No, Equipment Tag No, Equipment Name / Type, Service / Fluid, Design Pressure, Design Temperature, Operating Pressure, Operating Temperature, Material of Construction (MOC), Capacity / Size, Remarks. STRICT NO-GUESS RULE: Do NOT use ** stars. Do NOT invent tags. Only copy exact tag as written. If anything is not clearly visible in P&ID or Data Sheet, write - only. Do NOT guess MOC, Pressure, Temp. If no Data Sheet, and value not in P&ID, write -. If there are multiple P&IDs, give SEPARATE List for each P&ID - Do NOT mix."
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
        st.write("🔴 Red = Data nahi mila, `-` hai")
        df2 = parse_table(st.session_state.equip_text)
        if df2 is not None:
            show_table(df2)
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
                valve_prompt = "Extract complete VALVE LIST from this P&ID + Valve Data Sheet in a MARKDOWN TABLE with columns: Sr No, Valve Tag No, Valve Type, Line Number, Line Size (NPS), Service / Fluid, Design Pressure, Design Temperature, Operating Pressure, Operating Temperature, Pressure Rating / Class, Material of Construction (MOC), End Connection, Remarks. STRICT NO-GUESS RULE: Do NOT use ** stars. Do NOT invent / guess any Valve Tag. Only copy EXACT tag as written in P&ID. If anything is not clearly visible, write - only. Do NOT guess Pressure, Temp, MOC, Rating. IMPORTANT - GD MAT LIKHNA: GD / Gland Drain / Any GD related item ko Valve List me MAT DALO, usko SKIP karo. SIRF Universal Valve Tags lo: BV, GV, GLV, BFV, CV, CHV, PLV, NDV. SPECIALIZED: PSV aur PCV ko bhi lo, par Remarks me likho 'Specialized Item Hai'. If no Data Sheet and value not in P&ID, write -. If there are multiple P&IDs, give SEPARATE List for each P&ID - Do NOT mix."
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
        st.write("🔴 Red = Data nahi mila, `-` hai")
        df3 = parse_table(st.session_state.valve_text)
        if df3 is not None:
            show_table(df3)
            st.write(f"Total Valves: {len(df3)}")
            st.download_button("📥 DOWNLOAD VALVE EXCEL", data=df3.to_csv(index=False).encode(), file_name="Aditya_Valve_List.csv", mime="text/csv")
        else:
            st.write(clean_text(st.session_state.valve_text))

# ===== ISO CHECKING - PRECISE VERSION =====
with tab_iso:
    st.write("### 📐 STEP 1: Upload P&ID")
    st.write("📸 Clear HD Image - Blurry P&ID se ISO Check galat hoga")
    iso_pid_file = st.file_uploader("Insert P&ID Here", type=["jpg","png","jpeg","pdf"], key="iso_pid")
    if iso_pid_file:
        st.success("✅ P&ID Received!")
    st.write("### 📐 STEP 2: Upload Isometric Drawing")
    st.write("For Checking - Line Number, Size, Valve, Flow Direction, From-To Equipment")
    st.write("📸 Clear HD Image - ISO ka har Corner saaf dikhna chahiye")
    iso_drawing_file = st.file_uploader("Insert Isometric Drawing Here", type=["jpg","png","jpeg","pdf"], key="iso_drawing")
    if iso_drawing_file:
        st.success("✅ Isometric Drawing Received!")
    st.write("### ➕ Additional Images (Optional) - Agar 2-3 ISO / P&ID Hai To Yaha Dale")
    st.write("📸 Please Provide Clear HD Image - ISO ka Title Block Zoom karke yaha daalo")
    iso_additional = st.file_uploader("Add Additional ISO / P&ID Images Here - ISO 2, ISO 3", type=["jpg","png","jpeg","pdf"], key="iso_additional", accept_multiple_files=True)
    if iso_additional:
        st.success(f"✅ {len(iso_additional)} Additional Images Received!")
    st.write("### 📋 STEP 3: Upload Line List (Compulsory for Precise Check)")
    st.write("Line List se hi 100% Precise Check hoga. Bina Line List ke Check 70% hi hoga.")
    st.write("📸 Please Provide Clear HD Image")
    iso_line_file = st.file_uploader("Insert Line List Here", type=["jpg","png","jpeg","pdf","csv","xlsx"], key="iso_line")
    if iso_line_file:
        st.success("✅ Line List Received!")
    st.write("### 🔧 STEP 4: Upload Valve List (Compulsory for Precise Check)")
    st.write("Valve List se Missing / Extra Valve pakda jayega")
    st.write("📸 Please Provide Clear HD Image")
    iso_valve_file = st.file_uploader("Insert Valve List Here", type=["jpg","png","jpeg","pdf","csv","xlsx"], key="iso_valve")
    if iso_valve_file:
        st.success("✅ Valve List Received!")
    if st.button("📐 CHECK ISO vs P&ID - PRECISE CHECK", use_container_width=True):
        if not api_key:
            st.error("Please Enter API Key First")
        elif not iso_pid_file:
            st.warning("Please Upload P&ID First")
        elif not iso_drawing_file:
            st.warning("Please Upload Isometric Drawing In STEP 2 First")
        elif not iso_line_file:
            st.warning("⚠️ Precise Check ke liye Line List Compulsory hai. Please Upload Line List in STEP 3")
        elif not iso_valve_file:
            st.warning("⚠️ Precise Check ke liye Valve List Compulsory hai. Please Upload Valve List in STEP 4")
        else:
            with st.spinner("PRECISE ISO Checking... 3-Step Verification chal raha hai... Please Wait..."):
                iso_prompt = """You are a SENIOR Piping Checker with 20 Years Experience. You NEVER guess. You ONLY write what you SEE.
                IMAGES ORDER: Image 1 = P&ID, Image 2 = Isometric, Image 3 = Line List, Image 4 = Valve List
                STRICT NO-GUESS RULE: If anything is not clearly visible, write - only. Do NOT guess. Do NOT invent.
                3-STEP PRECISE METHOD:
                STEP A - EXTRACT FROM P&ID + LINE LIST + VALVE LIST: Line No, Size, From-To, Fluid, Valves, Flow, Flange.
                STEP B - EXTRACT FROM ISO: Title Block Line No, Size, Spec, From-To, North Arrow, Flow Arrow.
                STEP C - COMPARE 8 POINTS: 1. Line Number, 2. Line Size, 3. From-To, 4. Valve Tag, 5. Valve Type+Size, 6. Flow Direction, 7. Flange/Fitting, 8. Support/Slope/Drain.
                OUTPUT: MARKDOWN TABLE with columns: Sr No, Line Number, Check Point, As Per P&ID / Line List / Valve List, As Per Isometric, Status, Confidence, Remarks / Action Required
                Status: OK / MISMATCH / MISSING / EXTRA. Confidence: HIGH / MEDIUM / LOW.
                Do NOT use ** stars. If not visible write - . GD ko SKIP karo. If 2 P&ID/ISO hai to alag Report do. End me SUMMARY: Total, OK, MISMATCH, MISSING, EXTRA, -. Aur likho APPROVED YA REJECT - 1 bhi MISMATCH hai to REJECT / HOLD.
                """
                parts = [{"text": iso_prompt}]
                for f in [iso_pid_file, iso_drawing_file, iso_line_file, iso_valve_file]:
                    if f:
                        b64, mime = compress_image(f)
                        parts.append({"inline_data": {"mime_type": mime, "data": b64}})
                if iso_additional:
                    for f in iso_additional:
                        b64, mime = compress_image(f)
                        parts.append({"inline_data": {"mime_type": mime, "data": b64}})
                models = ["gemini-3.8-flash", "gemini-3.6-flash", "gemini-3.5-flash-lite"]
                done = False
                for model in models:
                    try:
                        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
                        r = requests.post(url, json={"contents": [{"parts": parts}]}, timeout=180)
                        if r.status_code == 200:
                            st.session_state.iso_text = r.json()["candidates"][0]["content"]["parts"][0]["text"]
                            st.success(f"🎉 PRECISE ISO Checking Done! Model: {model}")
                            done = True
                            break
                        else:
                            st.warning(f"{model} Failed Code: {r.status_code} - Trying Next...")
                    except:
                        st.warning(f"{model} Timed Out, Trying Next...")
                if not done:
                    st.error("Gemini Is Busy. Please Wait 2 Minutes And Try Again.")
    if st.session_state.iso_text:
        st.write("### 📐 RESULT - ISO CHECKING REPORT (PRECISE)")
        st.write("🔴 Red = MISMATCH / MISSING / `-` hai | 🟢 Green = OK hai")
        df4 = parse_table(st.session_state.iso_text)
        if df4 is not None:
            show_table(df4)
            st.write(f"Total Checks: {len(df4)}")
            st.download_button("📥 DOWNLOAD ISO CHECKING EXCEL", data=df4.to_csv(index=False).encode(), file_name="Aditya_ISO_Checking_Precise.csv", mime="text/csv")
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
                inst_prompt = "Extract complete INSTRUMENT LIST from this P&ID + Instrument Data Sheet in a MARKDOWN TABLE with columns: Sr No, Instrument Tag No, Instrument Type, Service / Fluid, Line Number / Equipment Tag, Range, Set Point / Alarm, Accuracy, Material of Construction (MOC), Power Supply, Remarks. STRICT NO-GUESS RULE: Do NOT use ** stars. Do NOT invent / guess any Instrument Tag. Only copy EXACT tag as written. If anything is not clearly visible, write - only. Do NOT guess Range, MOC, Power Supply. IMPORTANT - GD MAT LIKHNA: GD ko SKIP karo. SIRF PT, TT, FT, LT, PIC, TIC, FIC, LIC, PG, TG, LG, PS, TS, FS, LS lo. SPECIALIZED: PSV aur PCV ko bhi lo, Remarks me 'Specialized Item Hai' likho. If no Data Sheet and value not in P&ID, write -. If multiple P&IDs, give SEPARATE List for each - Do NOT mix."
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
        st.write("🔴 Red = Data nahi mila, `-` hai")
        df5 = parse_table(st.session_state.inst_text)
        if df5 is not None:
            show_table(df5)
            st.write(f"Total Instruments: {len(df5)}")
            st.download_button("📥 DOWNLOAD INSTRUMENT EXCEL", data=df5.to_csv(index=False).encode(), file_name="Aditya_Instrument_List.csv", mime="text/csv")
        else:
            st.write(clean_text(st.session_state.inst_text))

st.markdown("---")
st.markdown("<p style='text-align:center; color:#8B949E; font-size:13px;'>Piping Document Software | Developed by ADITYA</p>", unsafe_allow_html=True)
