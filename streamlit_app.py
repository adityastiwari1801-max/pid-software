import streamlit as st
import requests, base64, io
import pandas as pd
from PIL import Image

st.set_page_config(page_title="Piping Document Software - Aditya", layout="wide", page_icon="🏭")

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
    <p>Flow | Line List | Equipment List | Valve List | Valve MTO | Pipe MTO | ISO Checking | Instrument List</p>
    <p style="font-size:13px; color:#8B949E;">No Guessing - Only Document Data + Formula Calculation | Made for Engineers</p>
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

def highlight_dash(val):
    if isinstance(val, str) and val.strip() in ["-", "–", "Not Visible", "NOT VISIBLE", "Not visible", ""]:
        return "background-color: #FF4444; color: white; font-weight: 700;"
    if isinstance(val, str) and any(x in val.upper() for x in ["MISMATCH", "MISSING", "EXTRA", "REJECT", "HOLD", "HIGH VELOCITY", "NOT OK"]):
        return "background-color: #FF4444; color: white; font-weight: 700;"
    if isinstance(val, str) and val.strip().upper() in ["OK", "OK - SAFE"]:
        return "background-color: #1F8A70; color: white; font-weight: 700;"
    return ""

def show_table(df):
    try:
        styled = df.style.map(highlight_dash)
        st.dataframe(styled, use_container_width=True)
    except Exception:
        try:
            styled2 = df.style.applymap(highlight_dash)
            st.dataframe(styled2, use_container_width=True)
        except Exception:
            st.dataframe(df, use_container_width=True)

if "result_text" not in st.session_state: st.session_state.result_text = ""
if "flow_text" not in st.session_state: st.session_state.flow_text = ""
if "equip_text" not in st.session_state: st.session_state.equip_text = ""
if "valve_text" not in st.session_state: st.session_state.valve_text = ""
if "iso_text" not in st.session_state: st.session_state.iso_text = ""
if "inst_text" not in st.session_state: st.session_state.inst_text = ""
if "valve_mto_text" not in st.session_state: st.session_state.valve_mto_text = ""
if "pipe_mto_text" not in st.session_state: st.session_state.pipe_mto_text = ""

tab_flow, tab_line, tab_equip, tab_valve, tab_mto, tab_pipe_mto, tab_iso, tab_inst = st.tabs(["🌊  FLOW", "📋  LINE LIST", "⚙️  EQUIPMENT LIST", "🔧  VALVE LIST", "🧾  VALVE MTO", "📏  PIPE MTO", "📐  ISO CHECKING", "🎛️  INSTRUMENT LIST"])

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

with tab_line:
    st.write("### 📋 STEP 1: Upload P&ID")
    st.write("📸 Please Provide Clear HD Image - Blurry Photo Se Sahi Line List Nahi Aayega")
    pid_file = st.file_uploader("Upload P&ID Photo / PDF", type=["jpg","png","jpeg","pdf"], key="pid")
    st.write("### 📄 STEP 2: Upload Mass Calculation Data Sheet (Optional - Calculation ke liye)")
    st.write("Agar ye doge to hi Line Size + Pressure + Temp + Schedule + Pressure Drop + Velocity + Insulation Calculate hoga. Nahi doge to sirf P&ID wali List aayegi, baaki - aayega.")
    st.write("📸 Please Provide Clear HD Image")
    datasheet_file = st.file_uploader("Upload Mass Calculation Data Sheet - Optional", type=["jpg","png","jpeg","pdf","csv","xlsx"], key="ds")
    if datasheet_file:
        st.success("✅ Mass Calculation Data Sheet Received! Ab Full Calculation hoga.")
    else:
        st.info("ℹ️ Mass Sheet nahi diya hai - Sirf P&ID se Line List banegi. Calculation wale Column me - aayega.")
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
                    prompt = """You are a Piping Engineer. Mass Calculation Data Sheet IS GIVEN. So CALCULATE. Do NOT guess any other data.
                    Extract complete Line List in MARKDOWN TABLE with 20 columns: Line Number, Fluid / Service, Line Size (NPS), Piping Material Class, From-To Equipment, Design Pressure, Design Temperature, Operating Pressure, Operating Temperature, Velocity (m/s) + Velocity Check, Pressure Drop (bar/100m), Pipe Schedule / Thickness, Corrosion Allowance, Insulation Type and Thickness, Heat Tracing, Hydrotest Pressure, NDE Requirements, Pipe Schedule, Calculation Basis, Remarks.
                    FORMULAS - FOLLOW EXACTLY, SHOW IN Calculation Basis:
                    1. Density: Water / CWS = 1000, Toluene = 867, Benzoic Acid = 1270, Steam = 5 to 10 as per pressure, Air / Gas = 1.2 kg/m3. If unknown use 1000.
                    2. Volumetric Flow Q (m3/s) = Mass Flow (kg/hr) / (rho x 3600)
                    3. Velocity V: Liquid = 1.5 m/s, Steam / Vapour = 20 m/s, Gas = 15 m/s, Gravity / Drain = 0.8 m/s. Diameter D (m) = sqrt(4 x Q / (3.14 x V)). Convert to inch. Select NEAREST Standard NPS: 0.5, 0.75, 1, 1.5, 2, 3, 4, 6, 8, 10 inch.
                    4. Velocity Check: Calculate Actual Velocity = Q / Area of Selected NPS. If Liquid >3 m/s write HIGH VELOCITY - NOT OK, if 0.5-3 write OK - SAFE. If Steam >40 write HIGH, else OK.
                    5. Design Pressure = Operating Pressure x 1.1 + 2 bar. Design Temperature = Operating Temperature + 20 Deg C. Hydrotest Pressure = 1.5 x Design Pressure.
                    6. Pipe Schedule / Thickness: Use Barlow Formula t = (P x D) / (2 x S x E + P x Y). S for CS = 138 MPa, SS304 = 115 MPa. E = 1.0, Y = 0.4. Calculate t in mm. Then select Schedule: t <= 2.8 = Sch 10, <=3.9 = Sch 40, <=5.5 = Sch 80, >5.5 = Sch 160. If Pressure / Temp not in Mass Sheet, write - for Schedule. DO NOT guess Material.
                    7. Pressure Drop: Darcy Formula: Delta P (bar/100m) = (f x L x rho x V^2) / (2 x D x 100000). f = 0.02 for CS, 0.015 for SS. L = 100m. If Line Length not given, assume 100m and write 'Assumed 100m' in Calculation Basis. If Flow not given, write -.
                    8. Insulation Thickness: If Operating Temp <50 write - (No Insulation). 50-100 Deg C = 50mm, 100-200 = 75mm, >200 = 100mm. If Temp not given, write -.
                    9. NO-GUESS RULE: If Material Class / Corrosion Allowance / Heat Tracing / NDE is NOT in P&ID or Mass Sheet, write - ONLY. Never invent CS-150, SS304 etc.
                    10. Do NOT invent Line Number. Only copy exact Line Number from P&ID. If not visible write -.
                    11. Do NOT use ** stars. Plain text only.
                    """
                else:
                    prompt = """You are a Piping Engineer. ONLY P&ID IS GIVEN. Mass Calculation Data Sheet is NOT GIVEN. DO NOT CALCULATE ANYTHING.
                    Extract complete Line List from ONLY this P&ID in MARKDOWN TABLE with 20 columns: Line Number, Fluid / Service, Line Size (NPS), Piping Material Class, From-To Equipment, Design Pressure, Design Temperature, Operating Pressure, Operating Temperature, Velocity (m/s) + Velocity Check, Pressure Drop (bar/100m), Pipe Schedule / Thickness, Corrosion Allowance, Insulation Type and Thickness, Heat Tracing, Hydrotest Pressure, NDE Requirements, Pipe Schedule, Calculation Basis, Remarks.
                    STRICT NO-GUESS RULE - FOLLOW 100%:
                    1. Do NOT use ** stars. Plain text only.
                    2. ONLY copy what is CLEARLY WRITTEN in P&ID. Do NOT guess, Do NOT calculate, Do NOT invent.
                    3. JO NAHI DIKH RAHA WAHA SIRF - LIKHO: Agar Line Size / Design Pressure / Design Temp / Operating Pressure / Operating Temp / Hydrotest / Material Class / Schedule / Insulation / Velocity / Pressure Drop P&ID me nahi likha hai, to waha sirf - likho.
                    4. Kabhi bhi apne man se CS-150, SS304, 10 bar, 150 Deg C mat likho.
                    5. Calculation Basis column me write -.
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
    st.write("### 📄 STEP 2: Upload Equipment Data Sheet (Optional - Calculation ke liye)")
    st.write("Agar Data Sheet doge to hi Pump Head + Power + Tank Volume + Exchanger Duty Calculate hoga. Nahi doge to sirf List aayegi.")
    st.write("📸 Please Provide Clear HD Image")
    equip_ds_file = st.file_uploader("Upload Equipment Data Sheet - Optional", type=["jpg","png","jpeg","pdf","csv","xlsx"], key="equip_ds")
    if equip_ds_file:
        st.success("✅ Equipment Data Sheet Received! Ab Calculation hoga.")
    else:
        st.info("ℹ️ Data Sheet nahi diya - Sirf List banegi, Calculation me - aayega.")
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
                if equip_ds_file:
                    equip_prompt = """You are a Piping Engineer. Equipment Data Sheet IS GIVEN. So CALCULATE. Do NOT guess other data.
                    Extract EQUIPMENT LIST in MARKDOWN TABLE with columns: Sr No, Equipment Tag No, Equipment Name / Type, Service / Fluid, Design Pressure, Design Temperature, Operating Pressure, Operating Temperature, Material of Construction (MOC), Capacity / Size, Pump Head (m) + Power (kW), Tank / Vessel Volume (Liters), Heat Exchanger Duty (kW), Calculation Basis, Remarks.
                    FORMULAS:
                    1. Pump Head: Head (m) = (Discharge Pressure - Suction Pressure) in bar x 10.2 / Specific Gravity. If Pressure not in Data Sheet, write - for Head.
                    2. Pump Power: Power (kW) = (Mass Flow kg/hr / 3600 x Head x 9.81) / (Efficiency 0.65). If Flow / Head not given, write -.
                    3. Tank Volume: Volume (Liters) = 3.14 x (Dia/2)^2 x Height x 1000. Dia / Height must be from Data Sheet or P&ID. If not given, write -.
                    4. Exchanger Duty: Duty (kW) = Mass Flow (kg/s) x Cp x (Inlet Temp - Outlet Temp). Cp Water = 4.18, Toluene = 1.7, Steam = 2.0 kJ/kgK. If Flow / Temp not given, write -.
                    5. NO-GUESS: If Design Pressure / Temp / MOC not in P&ID or Data Sheet, write - ONLY. Never invent. Only exact Tag copy. If multiple P&IDs, separate List. Do NOT use ** stars.
                    """
                else:
                    equip_prompt = """You are a Piping Engineer. ONLY P&ID GIVEN. Data Sheet NOT GIVEN. DO NOT CALCULATE.
                    Extract EQUIPMENT LIST in MARKDOWN TABLE with columns: Sr No, Equipment Tag No, Equipment Name / Type, Service / Fluid, Design Pressure, Design Temperature, Operating Pressure, Operating Temperature, Material of Construction (MOC), Capacity / Size, Pump Head (m) + Power (kW), Tank / Vessel Volume (Liters), Heat Exchanger Duty (kW), Calculation Basis, Remarks.
                    STRICT: ONLY copy what is in P&ID. If anything not written, write - ONLY. Do NOT calculate Head, Power, Volume, Duty. Calculation Basis = -. Only exact Tag copy. Do NOT use ** stars. If multiple P&IDs, separate List.
                    """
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
    st.write("### 📄 STEP 2: Upload Valve Data Sheet (Optional - Cv Calculation ke liye)")
    st.write("Agar Valve Data Sheet + Flow + Pressure Drop doge to hi Cv Calculate hoga. Nahi doge to sirf List aayegi.")
    st.write("📸 Please Provide Clear HD Image")
    valve_ds_file = st.file_uploader("Upload Valve Data Sheet - Optional", type=["jpg","png","jpeg","pdf","csv","xlsx"], key="valve_ds")
    if valve_ds_file:
        st.success("✅ Valve Data Sheet Received! Ab Cv Calculation hoga.")
    else:
        st.info("ℹ️ Data Sheet nahi diya - Sirf List banegi, Cv me - aayega.")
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
                if valve_ds_file:
                    valve_prompt = """You are a Piping Engineer. Valve Data Sheet IS GIVEN. So CALCULATE Cv. Do NOT guess other data.
                    Extract VALVE LIST in MARKDOWN TABLE with columns: Sr No, Valve Tag No, Valve Type, Line Number, Line Size (NPS), Service / Fluid, Design Pressure, Design Temperature, Operating Pressure, Operating Temperature, Pressure Rating / Class, Material of Construction (MOC), End Connection, Cv Value, Valve Size Check, Calculation Basis, Remarks.
                    FORMULAS:
                    1. Cv for Liquid: Cv = Q (GPM) / sqrt(Delta P psi). Convert: Q GPM = Mass Flow kg/hr / (rho x 3.785 x 60). Delta P psi = Delta P bar x 14.5. If Flow or Delta P not in Data Sheet, write - for Cv.
                    2. Cv for Gas / Steam: Cv = Q (SCFM) / (1360 x sqrt(Delta P x P2 / (SG x T))). If data not given, write -.
                    3. Valve Size Check: Valve Size must = Line Size. If same write OK, if different write MISMATCH. If Line Size not given, write -.
                    4. NO-GUESS: If Pressure / Temp / MOC / Rating not in P&ID or Data Sheet, write - ONLY. GD ko SKIP karo. Only BV, GV, GLV, BFV, CV, CHV, PLV, NDV, PSV, PCV. PSV / PCV Remarks me 'Specialized Item Hai'. Do NOT use ** stars.
                    """
                else:
                    valve_prompt = """You are a Piping Engineer. ONLY P&ID GIVEN. Data Sheet NOT GIVEN. DO NOT CALCULATE.
                    Extract VALVE LIST in MARKDOWN TABLE with columns: Sr No, Valve Tag No, Valve Type, Line Number, Line Size (NPS), Service / Fluid, Design Pressure, Design Temperature, Operating Pressure, Operating Temperature, Pressure Rating / Class, Material of Construction (MOC), End Connection, Cv Value, Valve Size Check, Calculation Basis, Remarks.
                    STRICT: ONLY copy what is in P&ID. If anything not written, write - ONLY. Do NOT calculate Cv. Cv = -. Do NOT guess Pressure / Temp / MOC. GD ko SKIP karo. Only BV, GV, GLV, BFV, CV, CHV, PLV, NDV, PSV, PCV. Do NOT use ** stars.
                    """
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

with tab_mto:
    st.write("### 🧾 VALVE MTO - Material Take Off - Purchase ke liye")
    st.write("P&ID se Valve MTO banega - Same Valve Group hoke Quantity ke saath aayega. Purchase wala isi se Order karega.")
    st.write("📸 Please Provide Clear HD Image - P&ID saaf hona chahiye")
    mto_pid_file = st.file_uploader("Insert P&ID Here For Valve MTO", type=["jpg","png","jpeg","pdf"], key="mto_pid")
    if mto_pid_file:
        st.success("✅ P&ID Received For Valve MTO!")
    st.write("### 📄 STEP 2: Upload Valve Data Sheet (Optional - MOC / Rating ke liye)")
    st.write("Agar Valve Data Sheet doge to MOC + Rating 100% sahi aayega. Nahi doge to jo P&ID me likha hai wahi aayega, baaki - aayega.")
    st.write("📸 Please Provide Clear HD Image")
    mto_ds_file = st.file_uploader("Upload Valve Data Sheet - Optional", type=["jpg","png","jpeg","pdf","csv","xlsx"], key="mto_ds")
    if mto_ds_file:
        st.success("✅ Valve Data Sheet Received!")
    else:
        st.info("ℹ️ Data Sheet nahi diya - Sirf P&ID se MTO banega.")
    st.write("### ➕ Additional Images (Optional) - Agar 2-3 P&ID Hai To Yaha Dale")
    st.write("📸 Please Provide Clear HD Image")
    mto_additional = st.file_uploader("Add Additional P&ID Images Here - P&ID 2, P&ID 3", type=["jpg","png","jpeg","pdf"], key="mto_additional", accept_multiple_files=True)
    if mto_additional:
        st.success(f"✅ {len(mto_additional)} Additional P&ID Received!")
    if st.button("🧾 GENERATE VALVE MTO", use_container_width=True):
        if not api_key:
            st.error("Please Enter API Key First")
        elif not mto_pid_file:
            st.warning("Please Upload P&ID First")
        else:
            with st.spinner("Generating Valve MTO - Grouping Same Valves..."):
                mto_prompt = """You are a SENIOR Piping Engineer making VALVE MTO for PURCHASE. You NEVER guess. If not visible write - only. Do NOT use ** stars.
                STEP 1: First read ALL Valves from P&ID / Valve Data Sheet - Tag, Type, Size, Rating, MOC, End Connection, Service.
                STEP 2 - GROUPING IS MANDATORY: Group valves which are IDENTICAL in ALL 6 fields: Valve Type + Line Size (NPS) + Pressure Rating / Class + MOC + End Connection + Service. DO NOT group if even 1 field is different. Example: 3 Ball Valves 4 inch 150# CS Flanged Water = 1 Row, Quantity = 3 Nos, Tags = BV-202, BV-203, BV-204. If one is SS316, it is SEPARATE Row.
                OUTPUT: MARKDOWN TABLE with columns: Sr No, Item Code, Valve Type, Line Size (NPS), Pressure Rating / Class, MOC - Body / Trim, End Connection, Service / Fluid, Valve Tags Included, Quantity (Nos), Standard / Spec, Actuation, Remarks.
                RULES:
                1. GD ko SKIP karo. Only BV, GV, GLV, BFV, CV, CHV, PLV, NDV, PSV, PCV.
                2. Quantity = Count of Tags in that Group. Never write 1 if 3 same valves exist.
                3. If MOC / Rating / End Connection not in P&ID or Data Sheet, write - ONLY. Never invent CS, SS304, 150#.
                4. Item Code: Make like BV-4-150-CS-FLG. Format = Type-Size-Rating-MOC-Connection.
                5. Actuation: Manual unless Data Sheet says Motor / Pneumatic, else Manual.
                6. PSV / PCV Remarks me 'Specialized Item Hai - Separate PO'.
                7. End me SUMMARY: Total Different Items, Total Valves Quantity, Total Ball Valves, Total Gate, Total Globe, Total Check etc. If multiple P&IDs, separate MTO per P&ID, do NOT mix.
                """
                parts = [{"text": mto_prompt}]
                for f in [mto_pid_file, mto_ds_file]:
                    if f:
                        b64, mime = compress_image(f)
                        parts.append({"inline_data": {"mime_type": mime, "data": b64}})
                if mto_additional:
                    for f in mto_additional:
                        b64, mime = compress_image(f)
                        parts.append({"inline_data": {"mime_type": mime, "data": b64}})
                models = ["gemini-3.8-flash", "gemini-3.6-flash", "gemini-3.5-flash-lite"]
                done = False
                for model in models:
                    try:
                        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
                        r = requests.post(url, json={"contents": [{"parts": parts}]}, timeout=120)
                        if r.status_code == 200:
                            st.session_state.valve_mto_text = r.json()["candidates"][0]["content"]["parts"][0]["text"]
                            st.success(f"🎉 Valve MTO Ready! Model: {model}")
                            done = True
                            break
                        else:
                            st.warning(f"{model} Failed Code: {r.status_code} - Trying Next...")
                    except:
                        st.warning(f"{model} Timed Out, Trying Next...")
                if not done:
                    st.error("Gemini Is Busy. Please Wait 2 Minutes And Try Again.")
    if st.session_state.valve_mto_text:
        st.write("### 🧾 RESULT - VALVE MTO (Purchase ke liye)")
        st.write("🔴 Red = Data nahi mila, `-` hai | Quantity check karke hi Order karna")
        df_mto = parse_table(st.session_state.valve_mto_text)
        if df_mto is not None:
            show_table(df_mto)
            st.write(f"Total Different Items: {len(df_mto)}")
            st.download_button("📥 DOWNLOAD VALVE MTO EXCEL", data=df_mto.to_csv(index=False).encode(), file_name="Aditya_Valve_MTO.csv", mime="text/csv")
        else:
            st.write(clean_text(st.session_state.valve_mto_text))

with tab_pipe_mto:
    st.write("### 📏 PIPE MTO - Material Take Off - Purchase ke liye")
    st.write("ISO se Pipe Length + Fitting + Flange + Bolt + Gasket + Support nikalega. Purchase wala isi se Order karega.")
    st.write("### 📐 STEP 1: Upload Isometric Drawing (COMPULSORY - Length isi se aayegi)")
    st.write("📸 Clear HD Image - ISO ka har Corner saaf dikhna chahiye, Title Block Zoom karke daalo")
    pipe_iso_file = st.file_uploader("Insert Isometric Drawing Here", type=["jpg","png","jpeg","pdf"], key="pipe_iso")
    if pipe_iso_file:
        st.success("✅ ISO Received For Pipe MTO!")
    st.write("### 📋 STEP 2: Upload Line List (COMPULSORY - Size / Schedule / MOC ke liye)")
    st.write("📸 Please Provide Clear HD Image")
    pipe_line_file = st.file_uploader("Insert Line List Here", type=["jpg","png","jpeg","pdf","csv","xlsx"], key="pipe_line")
    if pipe_line_file:
        st.success("✅ Line List Received!")
    st.write("### 📄 STEP 3: Upload P&ID (Optional - Cross Check ke liye)")
    st.write("📸 Please Provide Clear HD Image")
    pipe_pid_file = st.file_uploader("Insert P&ID Here - Optional", type=["jpg","png","jpeg","pdf"], key="pipe_pid")
    if pipe_pid_file:
        st.success("✅ P&ID Received!")
    st.write("### 📄 STEP 4: Upload PMS - Piping Material Spec (Optional - Flange / Bolt / Gasket Type ke liye)")
    st.write("Agar PMS doge to Flange / Bolt / Gasket 100% sahi aayega. Nahi doge to Standard likh dunga.")
    st.write("📸 Please Provide Clear HD Image")
    pipe_pms_file = st.file_uploader("Insert PMS Here - Optional", type=["jpg","png","jpeg","pdf","csv","xlsx"], key="pipe_pms")
    if pipe_pms_file:
        st.success("✅ PMS Received!")
    else:
        st.info("ℹ️ PMS nahi diya - Standard Flange / Bolt / Gasket likhunga.")
    st.write("### ➕ Additional Images (Optional) - Agar 2-3 ISO Hai To Yaha Dale")
    st.write("📸 Please Provide Clear HD Image")
    pipe_additional = st.file_uploader("Add Additional ISO Images Here - ISO 2, ISO 3", type=["jpg","png","jpeg","pdf"], key="pipe_additional", accept_multiple_files=True)
    if pipe_additional:
        st.success(f"✅ {len(pipe_additional)} Additional ISO Received!")
    if st.button("📏 GENERATE PIPE MTO", use_container_width=True):
        if not api_key:
            st.error("Please Enter API Key First")
        elif not pipe_iso_file:
            st.warning("Please Upload ISO Drawing In STEP 1 First - Bina ISO ke Pipe MTO nahi banega")
        elif not pipe_line_file:
            st.warning("Please Upload Line List In STEP 2 First - Bina Line List ke Size / Schedule nahi pata chalega")
        else:
            with st.spinner("Generating Pipe MTO - ISO se Length + Fitting gin raha hu..."):
                pipe_mto_prompt = """You are a SENIOR Piping Engineer making PIPE MTO for PURCHASE. You NEVER guess. If not visible write - only. Do NOT use ** stars.
                IMAGES ORDER: Image 1 = Isometric Drawing (MASTER for Length + Fitting), Image 2 = Line List (MASTER for Size / Schedule / MOC), Image 3 = P&ID (Cross Check), Image 4 = PMS (Flange / Bolt / Gasket Type)
                SECTION A - PIPE:
                1. Read Pipe Length from ISO - ISO me jo Length likhi hai wahi likho. Never guess Length from P&ID.
                2. Pipe Quantity = Length in Meters. Add 5% Wastage / Cutting Allowance: Total Length = ISO Length x 1.05. Show both: ISO Length and Total Length with Wastage.
                3. Pipe Weight: Weight (Kg) = Total Length (m) x Kg per Meter. Kg per Meter from Standard Table: Use this EXACT Table - 1 inch Sch 40 = 2.50 kg/m, 1.5 inch Sch 40 = 4.05 kg/m, 2 inch Sch 40 = 5.44 kg/m, 3 inch Sch 40 = 8.63 kg/m, 4 inch Sch 40 = 12.80 kg/m, 6 inch Sch 40 = 19.00 kg/m, 8 inch Sch 40 = 28.20 kg/m. For Sch 80: 1 inch = 3.20, 2 inch = 7.48, 3 inch = 11.29, 4 inch = 15.27, 6 inch = 28.26, 8 inch = 42.55 kg/m. For Sch 10: 1 inch = 1.70, 2 inch = 3.90, 4 inch = 8.50, 6 inch = 12.90 kg/m. If Schedule not in Line List, write - for Weight.
                SECTION B - FITTINGS (ISO se gino):
                4. Elbow 90 Deg, Elbow 45 Deg, Tee Equal, Tee Reducing, Reducer Concentric, Reducer Eccentric, Coupling, Union, Cap - Har Fitting ko ISO se alag-alag gino. Never guess. If ISO me nahi dikh raha to 0 ya - likho.
                SECTION C - FLANGE / BOLT / GASKET:
                5. Flange Count: Har Flanged Joint pe 2 Flange lagte hai. Flange = (Valve Flanged Joints x 2) + (Equipment Flanged Joints x 2) + (ISO me dikh rahe Flange Symbols x 1). If Flange not in ISO, write -.
                6. Bolt Set: 1 Flange Pair = 1 Bolt Set. Bolt Set = Flange Pairs. Gasket = Flange Pairs. Bolt Material: If PMS given use PMS, else write A193 B7 / A194 2H Standard. Gasket: If PMS given use PMS, else Spiral Wound. If PMS not given and Flange not visible, write -.
                SECTION D - SUPPORT:
                7. Support Count: Support = Total Length / 3 Meters, Round Up. Example: 12.5m / 3 = 5 Supports. If Length not given, write -.
                OUTPUT: MARKDOWN TABLE with columns: Sr No, Item Description, Item Type, Line Number, Size (NPS), Schedule, MOC, Specification / Standard, Unit, ISO Quantity, Wastage / Allowance, Total Quantity, Weight (Kg), Remarks.
                RULES:
                1. GROUPING: Same Item ko Group karo. Example: 4 Elbow 90 Deg 4 inch Sch 40 CS = 1 Row, Quantity 4 Nos.
                2. If MOC / Schedule not in Line List, write - ONLY. Never invent CS, Sch 40.
                3. If 2 ISO hai to alag-alag MTO do, Mix mat karo.
                4. End me SUMMARY: Total Pipe Length (m), Total Pipe Weight (Kg), Total Elbow, Total Tee, Total Flange, Total Bolt Set, Total Gasket, Total Support.
                """
                parts = [{"text": pipe_mto_prompt}]
                for f in [pipe_iso_file, pipe_line_file, pipe_pid_file, pipe_pms_file]:
                    if f:
                        b64, mime = compress_image(f)
                        parts.append({"inline_data": {"mime_type": mime, "data": b64}})
                if pipe_additional:
                    for f in pipe_additional:
                        b64, mime = compress_image(f)
                        parts.append({"inline_data": {"mime_type": mime, "data": b64}})
                models = ["gemini-3.8-flash", "gemini-3.6-flash", "gemini-3.5-flash-lite"]
                done = False
                for model in models:
                    try:
                        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
                        r = requests.post(url, json={"contents": [{"parts": parts}]}, timeout=180)
                        if r.status_code == 200:
                            st.session_state.pipe_mto_text = r.json()["candidates"][0]["content"]["parts"][0]["text"]
                            st.success(f"🎉 Pipe MTO Ready! Model: {model}")
                            done = True
                            break
                        else:
                            st.warning(f"{model} Failed Code: {r.status_code} - Trying Next...")
                    except:
                        st.warning(f"{model} Timed Out, Trying Next...")
                if not done:
                    st.error("Gemini Is Busy. Please Wait 2 Minutes And Try Again.")
    if st.session_state.pipe_mto_text:
        st.write("### 📏 RESULT - PIPE MTO (Purchase ke liye)")
        st.write("🔴 Red = Data nahi mila, `-` hai | Length ISO se hi check karke Order karna")
        df_pipe = parse_table(st.session_state.pipe_mto_text)
        if df_pipe is not None:
            show_table(df_pipe)
            st.write(f"Total Different Items: {len(df_pipe)}")
            st.download_button("📥 DOWNLOAD PIPE MTO EXCEL", data=df_pipe.to_csv(index=False).encode(), file_name="Aditya_Pipe_MTO.csv", mime="text/csv")
        else:
            st.write(clean_text(st.session_state.pipe_mto_text))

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
            with st.spinner("PRECISE ISO Checking... Har Valve Alag-Alag Check ho raha hai... Please Wait..."):
                iso_prompt = """You are a SENIOR Piping Checker with 20 Years Experience. You NEVER guess. You ONLY write what you SEE. If not visible write - only.
                IMAGES ORDER: Image 1 = P&ID (MASTER), Image 2 = Isometric Drawing (CHECK KARNA HAI), Image 3 = Line List (FINAL REFERENCE), Image 4 = Valve List (FINAL REFERENCE)
                *** CRITICAL FIX - HAR VALVE ALAG ROW - KABHI EK ROW ME 2 VALVE MAT MILAO ***
                RULE 1 - VALVE CHECKING: Valve List me jitne Valve hai, utni ALAG-ALAG ROW banao. Example: Agar Valve List me BV-202, GLV-201, CHV-201 hai, to 3 ALAG ROW banao. Kabhi bhi 'Valve Tag' naam ki ek hi Row me saare Valve mat likho.
                RULE 2 - HAR VALVE KE LIYE 2 ROW: Har Valve ke liye 2 alag Row banao: (A) Valve Tag Check - Example Row: Check Point = 'Valve Tag - BV-202', As Per Valve List = BV-202, As Per ISO = BV-202 ya -. (B) Valve Type + Size Check - Example Row: Check Point = 'Valve Type + Size - BV-202', As Per Valve List = Ball Valve 4 inch, As Per ISO = Ball Valve 4 inch ya -.
                RULE 3 - MISSING: Agar Valve List me Valve hai aur ISO me nahi hai, to Status = MISSING likho, As Per ISO me - likho. Example: BV-202 Valve List me hai, ISO me nahi hai, to 2 Row banao dono me MISSING.
                RULE 4 - EXTRA: Agar ISO me Valve hai aur Valve List / P&ID me nahi hai, to Status = EXTRA likho.
                RULE 5 - PURA CHECK: Pehle ye 6 General Check karo: 1. Line Number, 2. Line Size, 3. From-To, 4. Flow Direction, 5. Flange / Fitting, 6. Support / Slope / Drain. Uske BAAD Valve List ke HAR Valve ki alag-alag Row banao. Koi Valve SKIP mat karo.
                RULE 6 - INSTRUMENT: Agar Instrument hai to usko bhi alag Row me Check karo.
                OUTPUT: MARKDOWN TABLE with columns: Sr No, Line Number, Check Point, As Per P&ID / Line List / Valve List, As Per Isometric, Status, Confidence, Remarks / Action Required
                Status: OK / MISMATCH / MISSING / EXTRA. Confidence: HIGH / MEDIUM / LOW. Do NOT use ** stars. If not visible write -. GD ko SKIP karo. If 2 P&ID / ISO hai to alag Report do. End me SUMMARY: Total, OK, MISMATCH, MISSING, EXTRA, -. Aur likho APPROVED YA REJECT - 1 bhi MISMATCH / MISSING hai to REJECT / HOLD.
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
    st.write("### 📄 STEP 2: Upload Instrument Data Sheet (Optional - Calculation ke liye)")
    st.write("Agar Data Sheet doge to hi Orifice Size + Valve Opening % Calculate hoga. Nahi doge to sirf List aayegi.")
    st.write("📸 Please Provide Clear HD Image")
    inst_ds_file = st.file_uploader("Upload Instrument Data Sheet - Optional", type=["jpg","png","jpeg","pdf","csv","xlsx"], key="inst_ds")
    if inst_ds_file:
        st.success("✅ Instrument Data Sheet Received! Ab Calculation hoga.")
    else:
        st.info("ℹ️ Data Sheet nahi diya - Sirf List banegi, Calculation me - aayega.")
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
                if inst_ds_file:
                    inst_prompt = """You are an Instrument Engineer. Instrument Data Sheet IS GIVEN. So CALCULATE. Do NOT guess other data.
                    Extract INSTRUMENT LIST in MARKDOWN TABLE with columns: Sr No, Instrument Tag No, Instrument Type, Service / Fluid, Line Number / Equipment Tag, Range, Set Point / Alarm, Accuracy, Material of Construction (MOC), Power Supply, Orifice Size (mm), Control Valve Opening (%), Calculation Basis, Remarks.
                    FORMULAS:
                    1. Orifice Size: d (mm) = 12.7 x sqrt(Q (m3/hr) / (C x sqrt(Delta P / rho))). C = 0.61. If Q or Delta P not in Data Sheet, write - for Orifice.
                    2. Control Valve Opening: Opening % = (Actual Flow / Max Flow) x 100. If Flow not in Data Sheet, write -.
                    3. NO-GUESS: If Range / Set Point / Accuracy / MOC / Power not in P&ID or Data Sheet, write - ONLY. GD ko SKIP karo. Only PT, TT, FT, LT, PIC, TIC, FIC, LIC, PG, TG, LG, PS, TS, FS, LS, PSV, PCV. PSV / PCV Remarks me 'Specialized Item Hai'. Do NOT use ** stars.
                    """
                else:
                    inst_prompt = """You are an Instrument Engineer. ONLY P&ID GIVEN. Data Sheet NOT GIVEN. DO NOT CALCULATE.
                    Extract INSTRUMENT LIST in MARKDOWN TABLE with columns: Sr No, Instrument Tag No, Instrument Type, Service / Fluid, Line Number / Equipment Tag, Range, Set Point / Alarm, Accuracy, Material of Construction (MOC), Power Supply, Orifice Size (mm), Control Valve Opening (%), Calculation Basis, Remarks.
                    STRICT: ONLY copy what is in P&ID. If anything not written, write - ONLY. Do NOT calculate Orifice / Opening. Both = -. GD ko SKIP karo. Only PT, TT, FT, LT, PIC, TIC, FIC, LIC, PG, TG, LG, PS, TS, FS, LS, PSV, PCV. Do NOT use ** stars.
                    """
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
