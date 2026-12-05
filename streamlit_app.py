import streamlit as st
import requests, base64, io
import pandas as pd
from PIL import Image

st.set_page_config(page_title="Piping Document Software - Aditya", layout="wide", page_icon="🏭")

def create_pdf(df, title):
    try:
        from fpdf import FPDF
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", "B", 16)
        pdf.cell(0, 12, title, ln=True, align="C")
        pdf.set_font("Arial", "", 10)
        pdf.cell(0, 8, "Piping Document Software | Developed by ADITYA", ln=True, align="C")
        pdf.ln(5)
        if df is not None and len(df) > 0:
            pdf.set_font("Arial", "B", 8)
            col_w = 190 / len(df.columns)
            for col in df.columns:
                pdf.cell(col_w, 8, str(col)[:18], border=1)
            pdf.ln()
            pdf.set_font("Arial", "", 7)
            for _, row in df.iterrows():
                for val in row:
                    pdf.cell(col_w, 7, str(val)[:20], border=1)
                pdf.ln()
                if pdf.get_y() > 260:
                    pdf.add_page()
        else:
            pdf.set_font("Arial", "", 11)
            pdf.multi_cell(0, 8, "No Data")
        return pdf.output(dest="S").encode("latin-1", errors="ignore")
    except Exception as e:
        return f"PDF Error: {e}".encode()

def create_text_pdf(text, title):
    try:
        from fpdf import FPDF
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", "B", 16)
        pdf.cell(0, 12, title, ln=True, align="C")
        pdf.set_font("Arial", "", 10)
        pdf.multi_cell(0, 7, text[:8000])
        return pdf.output(dest="S").encode("latin-1", errors="ignore")
    except:
        return text.encode()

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
    div[data-testid="stDownloadButton"] > button { background: #1F8A70 !important; color: #FFFFFF !important; font-weight: 700 !important; border-radius: 8px !important; border: none !important; }
    div[data-testid="stDownloadButton"] > button * { color: #FFFFFF !important; }
    div[data-testid="stFileUploader"] { background: #161A21 !important; border-radius: 10px !important; padding: 14px !important; border: 1px dashed #3A4150 !important; }
    div[data-testid="stFileUploader"] * { color: #C9D1D9 !important; }
    div[data-testid="stFileUploader"] section { background: #1F242D !important; border-radius: 8px !important; }
    div[data-testid="stFileUploader"] section button { background: #FFFFFF !important; color: #000000 !important; }
    div[data-testid="stFileUploader"] section button * { color: #000000 !important; }
    .stDataFrame { background: white; border-radius: 10px; overflow: hidden; border: 1px solid #23272F; }
    .stDataFrame * { color: #222222 !important; }
    input[type="password"], input[type="text"], input[type="number"] { background: #161A21 !important; color: #FFFFFF !important; border: 1px solid #2E3440 !important; border-radius: 8px !important; }
    div[data-testid="stAlert"] { background: #161A21 !important; border: 1px solid #2E3440 !important; border-radius: 10px !important; }
    div[data-testid="stAlert"] * { color: #FFFFFF !important; }
    hr { border: 1px solid #23272F !important; }
    .dash-card { background: #1F242D; padding: 18px; border-radius: 12px; border: 1px solid #2E3440; text-align: center; }
    .dash-card h2 { font-size: 28px !important; margin: 0px !important; color: #FFFFFF !important; }
    .dash-card p { font-size: 13px !important; color: #8B949E !important; margin: 5px 0 0 0 !important; }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="top-card">
    <h1>🏭 PIPING DOCUMENT SOFTWARE</h1>
    <p style="font-size:18px; font-weight:700; color:#FFFFFF !important;">BY ADITYA</p>
    <p>Dashboard | Flow | Line List | Equipment | Valve | Valve MTO | Pipe MTO | ISO Checking | Instrument | Auto Calculation</p>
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

# ========== FIX: SHARED P&ID + PLUS LOGIC ==========
# Ek tab me dala to sab tab me chalega - isliye Upload First dobara nahi bolega
for _k in ["shared_pid_bytes","shared_pid_name","shared_pid_type"]:
    if _k not in st.session_state: st.session_state[_k] = None
for _k in ["show_flow_add","show_line_add","show_equip_add","show_valve_add","show_mto_add","show_pipe_add","show_iso_add","show_inst_add"]:
    if _k not in st.session_state: st.session_state[_k] = False

def save_shared_pid(file):
    # File ko bytes me save karo taaki tab badalne par bhi rahe
    if file is not None:
        try:
            file.seek(0)
            st.session_state["shared_pid_bytes"] = file.read()
            st.session_state["shared_pid_name"] = file.name
            st.session_state["shared_pid_type"] = file.type
            file.seek(0)
        except: pass

def get_effective_pid(tab_file):
    # 1. Is tab ki file hai to wahi lo, 2. Nahi hai to shared wali lo
    if tab_file is not None:
        save_shared_pid(tab_file)
        return tab_file
    if st.session_state.get("shared_pid_bytes"):
        return io.BytesIO(st.session_state["shared_pid_bytes"])
    return None

def pid_uploader_with_plus(label, tab_key, show_key, main_key):
    # Sirf 1st box dikhega + Plus button. Plus dabane par hi Additional khulega
    c1, c2 = st.columns([10, 1])
    with c1:
        f = st.file_uploader(label, type=["jpg","png","jpeg","pdf"], key=main_key)
    with c2:
        st.write("")
        if st.button("＋", key=tab_key):
            st.session_state[show_key] = True
    # Effective file - is tab ya shared
    eff = get_effective_pid(f)
    if eff is not None and f is None:
        st.success(f"✅ P&ID Received: {st.session_state.get('shared_pid_name','')}")
    elif f is not None:
        st.success("✅ P&ID Received!")
    # Additional sirf Plus dabane par
    add_files = []
    if st.session_state.get(show_key, False):
        add_files = st.file_uploader("Additional P&ID", type=["jpg","png","jpeg","pdf"], key=main_key+"_add", accept_multiple_files=True)
        if add_files:
            st.success(f"✅ {len(add_files)} Additional P&ID Received!")
        if st.button("✕ Close Additional", key=tab_key+"_close"):
            st.session_state[show_key] = False
            st.rerun()
    return eff, add_files

def compress_image(file):
    try:
        # BytesIO ya UploadedFile dono handle kare
        if isinstance(file, io.BytesIO):
            file.seek(0)
            data = file.read()
            file.seek(0)
            # PIL ke liye temp
            img = Image.open(io.BytesIO(data))
            img.thumbnail((1200, 1200))
            buf = io.BytesIO()
            img.convert("RGB").save(buf, format="JPEG", quality=75)
            return base64.b64encode(buf.getvalue()).decode(), "image/jpeg"
        img = Image.open(file)
        img.thumbnail((1200, 1200))
        buf = io.BytesIO()
        img.convert("RGB").save(buf, format="JPEG", quality=75)
        return base64.b64encode(buf.getvalue()).decode(), "image/jpeg"
    except:
        try: file.seek(0)
        except: pass
        try:
            return base64.b64encode(file.read()).decode(), getattr(file, "type", "application/pdf") or "application/pdf"
        except:
            # BytesIO fallback
            d = st.session_state.get("shared_pid_bytes", b"")
            return base64.b64encode(d).decode(), "image/jpeg"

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
        st.dataframe(df.style.map(highlight_dash), use_container_width=True)
    except Exception:
        try:
            st.dataframe(df.style.applymap(highlight_dash), use_container_width=True)
        except Exception:
            st.dataframe(df, use_container_width=True)

for k in ["result_text","flow_text","equip_text","valve_text","iso_text","inst_text","valve_mto_text","pipe_mto_text"]:
    if k not in st.session_state: st.session_state[k] = ""

def get_count(txt):
    df = parse_table(txt) if txt else None
    return len(df) if df is not None else 0

tab_dash, tab_flow, tab_line, tab_equip, tab_valve, tab_mto, tab_pipe_mto, tab_iso, tab_inst, tab_calc = st.tabs(["📊  DASHBOARD", "🌊  FLOW", "📋  LINE LIST", "⚙️  EQUIPMENT", "🔧  VALVE LIST", "🧾  VALVE MTO", "📏  PIPE MTO", "📐  ISO CHECKING", "🎛️  INSTRUMENT", "🧮  AUTO CALC"])

with tab_dash:
    st.write("### 📊 PROJECT DASHBOARD - Ek Nazar Me Sab Kuch")
    line_c = get_count(st.session_state.result_text)
    equip_c = get_count(st.session_state.equip_text)
    valve_c = get_count(st.session_state.valve_text)
    inst_c = get_count(st.session_state.inst_text)
    vmto_c = get_count(st.session_state.valve_mto_text)
    pmto_c = get_count(st.session_state.pipe_mto_text)
    iso_c = get_count(st.session_state.iso_text)
    c1, c2, c3, c4 = st.columns(4)
    with c1: st.markdown(f'<div class="dash-card"><h2>{line_c}</h2><p>📋 TOTAL LINES</p></div>', unsafe_allow_html=True)
    with c2: st.markdown(f'<div class="dash-card"><h2>{equip_c}</h2><p>⚙️ TOTAL EQUIPMENT</p></div>', unsafe_allow_html=True)
    with c3: st.markdown(f'<div class="dash-card"><h2>{valve_c}</h2><p>🔧 TOTAL VALVES</p></div>', unsafe_allow_html=True)
    with c4: st.markdown(f'<div class="dash-card"><h2>{inst_c}</h2><p>🎛️ TOTAL INSTRUMENTS</p></div>', unsafe_allow_html=True)
    st.write("")
    c5, c6, c7, c8 = st.columns(4)
    with c5: st.markdown(f'<div class="dash-card"><h2>{vmto_c}</h2><p>🧾 VALVE MTO ITEMS</p></div>', unsafe_allow_html=True)
    with c6: st.markdown(f'<div class="dash-card"><h2>{pmto_c}</h2><p>📏 PIPE MTO ITEMS</p></div>', unsafe_allow_html=True)
    with c7: st.markdown(f'<div class="dash-card"><h2>{iso_c}</h2><p>📐 ISO CHECKS</p></div>', unsafe_allow_html=True)
    with c8: st.markdown(f'<div class="dash-card"><h2>{line_c+equip_c+valve_c+inst_c}</h2><p>🏭 TOTAL ITEMS</p></div>', unsafe_allow_html=True)
    st.write("")
    st.write("### 📈 Project Summary Table")
    summary = pd.DataFrame([
        ["Line List", line_c, "Lines Extracted from P&ID"],
        ["Equipment List", equip_c, "Equipment Extracted"],
        ["Valve List", valve_c, "Valves Extracted"],
        ["Instrument List", inst_c, "Instruments Extracted"],
        ["Valve MTO", vmto_c, "Grouped Items for Purchase"],
        ["Pipe MTO", pmto_c, "Pipe + Fitting Items for Purchase"],
        ["ISO Checking", iso_c, "Total Checks Done"],
    ], columns=["Document", "Count", "Remarks"])
    st.dataframe(summary, use_container_width=True)
    total_docs = 7
    done_docs = sum([1 for x in [line_c, equip_c, valve_c, inst_c, vmto_c, pmto_c, iso_c] if x>0])
    st.write(f"### ✅ Project Completion: {done_docs} / {total_docs} Documents Done - {int(done_docs/total_docs*100)}%")
    st.progress(done_docs/total_docs)
    if done_docs == 7:
        st.success("🎉 Project 100% Complete! Ab Full PDF Download karo niche se.")
    if st.button("📄 DOWNLOAD FULL PROJECT PDF - Sab Kuch Ek Saath", use_container_width=True):
        full_text = f"PIPING PROJECT SUMMARY - BY ADITYA\n\nTotal Lines: {line_c}\nTotal Equipment: {equip_c}\nTotal Valves: {valve_c}\nTotal Instruments: {inst_c}\nValve MTO Items: {vmto_c}\nPipe MTO Items: {pmto_c}\nISO Checks: {iso_c}\n\n--- LINE LIST ---\n{st.session_state.result_text}\n\n--- VALVE LIST ---\n{st.session_state.valve_text}\n\n--- VALVE MTO ---\n{st.session_state.valve_mto_text}\n\n--- PIPE MTO ---\n{st.session_state.pipe_mto_text}\n\n--- ISO CHECKING ---\n{st.session_state.iso_text}\n"
        pdf_bytes = create_text_pdf(full_text, "FULL PROJECT REPORT - ADITYA")
        st.download_button("📥 CLICK TO DOWNLOAD FULL PDF", data=pdf_bytes, file_name="Aditya_Full_Project.pdf", mime="application/pdf")

with tab_flow:
    st.write("### 🌊 Upload P&ID For Flow")
    flow_pid_file, flow_additional = pid_uploader_with_plus("Insert P&ID Here For Flow", "flow_plus", "show_flow_add", "flow_pid")
    if st.button("🚀 SHOW FLOW", use_container_width=True):
        if not api_key: st.error("Please Enter API Key First")
        elif not flow_pid_file: st.warning("Please Upload P&ID First")
        else:
            with st.spinner("Extracting Flow..."):
                flow_prompt = "Look at these P&ID images and explain step-by-step FLOW in simple English. Do NOT use ** stars. If there are multiple P&IDs, give SEPARATE FLOW for each. Where does it start, which Equipment does it pass through, where does it end. If something is not visible, write - . Do NOT guess. For FROM-TO, always write FROM Equipment TO Equipment, never write / - . If TO is on next page write TO CONTINUED - PAGE 2."
                parts = [{"text": flow_prompt}]
                b64, mime = compress_image(flow_pid_file)
                parts.append({"inline_data": {"mime_type": mime, "data": b64}})
                if flow_additional:
                    for f in flow_additional:
                        b642, mime2 = compress_image(f)
                        parts.append({"inline_data": {"mime_type": mime2, "data": b642}})
                models = ["gemini-3.6-flash", "gemini-3.8-flash", "gemini-3.5-flash-lite"]
                done=False
                for model in models:
                    try:
                        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
                        r = requests.post(url, json={"contents": [{"parts": parts}]}, timeout=120)
                        if r.status_code==200:
                            st.session_state.flow_text = clean_text(r.json()["candidates"][0]["content"]["parts"][0]["text"])
                            st.success(f"🎉 Flow Found! Model: {model}"); done=True; break
                    except: pass
                if not done: st.error("Gemini Is Busy. Try Again.")
    if st.session_state.flow_text:
        st.write("### 🌊 FLOW - From Start To End")
        st.info(st.session_state.flow_text)
        st.download_button("📄 DOWNLOAD FLOW PDF", data=create_text_pdf(st.session_state.flow_text, "FLOW REPORT - ADITYA"), file_name="Aditya_Flow.pdf", mime="application/pdf")

with tab_line:
    st.write("### 📋 STEP 1: Upload P&ID")
    pid_file, line_additional = pid_uploader_with_plus("Upload P&ID Photo / PDF", "line_plus", "show_line_add", "pid")
    st.write("### 📄 STEP 2: Upload Mass Calculation Data Sheet (Optional)")
    datasheet_file = st.file_uploader("Upload Mass Calculation Data Sheet - Optional", type=["jpg","png","jpeg","pdf","csv","xlsx"], key="ds")
    if datasheet_file: st.success("✅ Mass Sheet Received!")
    if st.button("⚡ Generate"):
        if not api_key: st.error("Please Enter API Key First")
        elif not pid_file: st.warning("Please Upload P&ID First")
        else:
            with st.spinner("Generating Line List..."):
                if datasheet_file:
                    prompt = """You are a Piping Engineer. Mass Calculation Data Sheet IS GIVEN. So CALCULATE. Do NOT guess any other data. Extract complete Line List in MARKDOWN TABLE with 20 columns: Line Number, Fluid / Service, Line Size (NPS), Piping Material Class, From-To Equipment, Design Pressure, Design Temperature, Operating Pressure, Operating Temperature, Velocity (m/s) + Velocity Check, Pressure Drop (bar/100m), Pipe Schedule / Thickness, Corrosion Allowance, Insulation Type and Thickness, Heat Tracing, Hydrotest Pressure, NDE Requirements, Pipe Schedule, Calculation Basis, Remarks. FROM-TO SPECIAL RULE - FOLLOW 100%: 1. From-To ko kabhi / - mat likho. 2. Line ko START se END tak FOLLOW karo. FROM = jaha se Line nikli, TO = jaha jaake khatam hui. 3. Agar Line P&ID ke bahar ja rahi hai aur likha hai TO PAGE 2 / CONTINUED, to likho FROM CWS HEADER TO CONTINUED - PAGE 2. 4. Agar Equipment me ja rahi hai to TAG likho - Example FROM CWS HEADER TO REACTOR R-101. 5. Agar Header me mil rahi hai to likho FROM PUMP P-101 TO CWS HEADER. 6. Agar bilkul TO nahi dikh raha to likho FROM CWS HEADER TO NOT VISIBLE - CHECK P&ID. Sirf - mat likho. FORMULAS: Density Water=1000, Toluene=867, Steam=5-10, Air=1.2. Q=Mass/(rho*3600). V Liquid=1.5, Steam=20, Gas=15. D=sqrt(4Q/(3.14*V)). Select Nearest NPS. Velocity Check Liquid >3 HIGH, else OK. Design Pressure=Op*1.1+2. Design Temp=Op+20. Hydrotest=1.5*Design. Barlow t=(P*D)/(2*S*E+P*Y). S CS=138, SS=115. Schedule t<=2.8 Sch10, <=3.9 Sch40, <=5.5 Sch80, >5.5 Sch160. Pressure Drop Darcy f=0.02 CS, 0.015 SS. Insulation <50 -, 50-100=50mm, 100-200=75mm, >200=100mm. NO-GUESS: If not in docs write - only. Do NOT use ** stars."""
                else:
                    prompt = """You are a Piping Engineer. ONLY P&ID GIVEN. DO NOT CALCULATE. Extract Line List in MARKDOWN TABLE with 20 columns: Line Number, Fluid / Service, Line Size (NPS), Piping Material Class, From-To Equipment, Design Pressure, Design Temperature, Operating Pressure, Operating Temperature, Velocity (m/s) + Velocity Check, Pressure Drop (bar/100m), Pipe Schedule / Thickness, Corrosion Allowance, Insulation Type and Thickness, Heat Tracing, Hydrotest Pressure, NDE Requirements, Pipe Schedule, Calculation Basis, Remarks. FROM-TO SPECIAL RULE - FOLLOW 100%: 1. From-To ko kabhi / - mat likho. 2. Line ko START se END tak FOLLOW karo. FROM = jaha se Line nikli, TO = jaha jaake khatam hui. 3. Agar Line P&ID ke bahar ja rahi hai aur likha hai TO PAGE 2 / CONTINUED, to likho FROM CWS HEADER TO CONTINUED - PAGE 2. 4. Agar Equipment me ja rahi hai to TAG likho - Example FROM CWS HEADER TO REACTOR R-101, FROM TOLUENE HEADER TO PUMP P-101. 5. Agar Header me mil rahi hai to likho FROM PUMP P-101 TO CWS HEADER. 6. Agar bilkul TO nahi dikh raha to likho FROM CWS HEADER TO NOT VISIBLE - CHECK P&ID. Sirf - mat likho. 7. Har Line ka From-To alag-alag likho. STRICT: Only copy what is in P&ID. If Pressure / Temp / Material not written write - ONLY. Do NOT use ** stars."""
                parts=[{"text": prompt}]
                for f in [pid_file, datasheet_file]:
                    if f:
                        b64,mime=compress_image(f); parts.append({"inline_data":{"mime_type":mime,"data":b64}})
                if line_additional:
                    for f in line_additional:
                        b64,mime=compress_image(f); parts.append({"inline_data":{"mime_type":mime,"data":b64}})
                models=["gemini-3.8-flash","gemini-3.5-flash-lite","gemini-3.6-flash"]
                done=False
                for model in models:
                    try:
                        url=f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
                        r=requests.post(url, json={"contents":[{"parts":parts}]}, timeout=120)
                        if r.status_code==200:
                            st.session_state.result_text=r.json()["candidates"][0]["content"]["parts"][0]["text"]; st.success(f"✅ Completed! Model: {model}"); done=True; break
                    except: pass
                if not done: st.error("Gemini Is Busy. Try Again.")
    if st.session_state.result_text:
        st.write("### 📋 RESULT - LINE LIST")
        df=parse_table(st.session_state.result_text)
        if df is not None:
            show_table(df); st.write(f"Total Lines: {len(df)}")
            st.download_button("📥 DOWNLOAD EXCEL", data=df.to_csv(index=False).encode(), file_name="Aditya_Line_List.csv", mime="text/csv")
            st.download_button("📄 DOWNLOAD PDF", data=create_pdf(df, "LINE LIST - ADITYA"), file_name="Aditya_Line_List.pdf", mime="application/pdf")
        else: st.write(clean_text(st.session_state.result_text))

with tab_equip:
    st.write("### ⚙️ STEP 1: Upload P&ID")
    equip_pid_file, equip_additional = pid_uploader_with_plus("Insert P&ID Here For Equipment List", "equip_plus", "show_equip_add", "equip_pid")
    equip_ds_file = st.file_uploader("Upload Equipment Data Sheet - Optional", type=["jpg","png","jpeg","pdf","csv","xlsx"], key="equip_ds")
    if st.button("⚙️ SHOW EQUIPMENT LIST", use_container_width=True):
        if not api_key: st.error("Please Enter API Key First")
        elif not equip_pid_file: st.warning("Please Upload P&ID First")
        else:
            with st.spinner("Extracting..."):
                equip_prompt = """You are a Piping Engineer. Extract EQUIPMENT LIST in MARKDOWN TABLE: Sr No, Equipment Tag No, Equipment Name / Type, Service / Fluid, Design Pressure, Design Temperature, Operating Pressure, Operating Temperature, Material of Construction (MOC), Capacity / Size, Pump Head (m) + Power (kW), Tank / Vessel Volume (Liters), Heat Exchanger Duty (kW), Calculation Basis, Remarks. If Data Sheet given CALCULATE: Head=(Dp-Sp)*10.2/SG, Power=(Mass/3600*Head*9.81)/0.65, Volume=3.14*(D/2)^2*H*1000, Duty=Mass*Cp*(T1-T2). If not given write -. NO-GUESS. Do NOT use ** stars. For FROM-TO always write FROM Equipment TO Equipment, never / -."""
                parts=[{"text": equip_prompt}]
                for f in [equip_pid_file, equip_ds_file]:
                    if f:
                        b64,mime=compress_image(f); parts.append({"inline_data":{"mime_type":mime,"data":b64}})
                if equip_additional:
                    for f in equip_additional:
                        b64,mime=compress_image(f); parts.append({"inline_data":{"mime_type":mime,"data":b64}})
                models=["gemini-3.6-flash","gemini-3.8-flash","gemini-3.5-flash-lite"]
                done=False
                for model in models:
                    try:
                        url=f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
                        r=requests.post(url, json={"contents":[{"parts":parts}]}, timeout=120)
                        if r.status_code==200:
                            st.session_state.equip_text=r.json()["candidates"][0]["content"]["parts"][0]["text"]; st.success(f"🎉 Found! {model}"); done=True; break
                    except: pass
                if not done: st.error("Gemini Busy.")
    if st.session_state.equip_text:
        df2=parse_table(st.session_state.equip_text)
        if df2 is not None:
            show_table(df2); st.write(f"Total Equipment: {len(df2)}")
            st.download_button("📥 DOWNLOAD EXCEL", data=df2.to_csv(index=False).encode(), file_name="Aditya_Equipment_List.csv", mime="text/csv")
            st.download_button("📄 DOWNLOAD PDF", data=create_pdf(df2, "EQUIPMENT LIST - ADITYA"), file_name="Aditya_Equipment_List.pdf", mime="application/pdf")
        else: st.write(clean_text(st.session_state.equip_text))

with tab_valve:
    st.write("### 🔧 STEP 1: Upload P&ID")
    valve_pid_file, valve_additional = pid_uploader_with_plus("Insert P&ID Here For Valve List", "valve_plus", "show_valve_add", "valve_pid")
    valve_ds_file = st.file_uploader("Upload Valve Data Sheet - Optional", type=["jpg","png","jpeg","pdf","csv","xlsx"], key="valve_ds")
    if st.button("🔧 SHOW VALVE LIST", use_container_width=True):
        if not api_key: st.error("Please Enter API Key First")
        elif not valve_pid_file: st.warning("Please Upload P&ID First")
        else:
            with st.spinner("Extracting..."):
                valve_prompt = """You are a Piping Engineer. Extract VALVE LIST in MARKDOWN TABLE: Sr No, Valve Tag No, Valve Type, Line Number, Line Size (NPS), Service / Fluid, Design Pressure, Design Temperature, Operating Pressure, Operating Temperature, Pressure Rating / Class, Material of Construction (MOC), End Connection, Cv Value, Valve Size Check, Calculation Basis, Remarks. If Data Sheet given CALCULATE Cv: Liquid Cv=Q(GPM)/sqrt(DeltaP psi). If not given Cv=-. NO-GUESS. GD SKIP. Only BV,GV,GLV,BFV,CV,CHV,PLV,NDV,PSV,PCV. Do NOT use ** stars."""
                parts=[{"text": valve_prompt}]
                for f in [valve_pid_file, valve_ds_file]:
                    if f:
                        b64,mime=compress_image(f); parts.append({"inline_data":{"mime_type":mime,"data":b64}})
                if valve_additional:
                    for f in valve_additional:
                        b64,mime=compress_image(f); parts.append({"inline_data":{"mime_type":mime,"data":b64}})
                models=["gemini-3.6-flash","gemini-3.8-flash","gemini-3.5-flash-lite"]
                done=False
                for model in models:
                    try:
                        url=f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
                        r=requests.post(url, json={"contents":[{"parts":parts}]}, timeout=120)
                        if r.status_code==200:
                            st.session_state.valve_text=r.json()["candidates"][0]["content"]["parts"][0]["text"]; st.success(f"🎉 Found! {model}"); done=True; break
                    except: pass
                if not done: st.error("Gemini Busy.")
    if st.session_state.valve_text:
        df3=parse_table(st.session_state.valve_text)
        if df3 is not None:
            show_table(df3); st.write(f"Total Valves: {len(df3)}")
            st.download_button("📥 DOWNLOAD EXCEL", data=df3.to_csv(index=False).encode(), file_name="Aditya_Valve_List.csv", mime="text/csv")
            st.download_button("📄 DOWNLOAD PDF", data=create_pdf(df3, "VALVE LIST - ADITYA"), file_name="Aditya_Valve_List.pdf", mime="application/pdf")
        else: st.write(clean_text(st.session_state.valve_text))

with tab_mto:
    st.write("### 🧾 VALVE MTO - Purchase ke liye")
    mto_pid_file, mto_additional = pid_uploader_with_plus("Insert P&ID Here For Valve MTO", "mto_plus", "show_mto_add", "mto_pid")
    mto_ds_file = st.file_uploader("Upload Valve Data Sheet - Optional", type=["jpg","png","jpeg","pdf","csv","xlsx"], key="mto_ds")
    if st.button("🧾 GENERATE VALVE MTO", use_container_width=True):
        if not api_key: st.error("Please Enter API Key First")
        elif not mto_pid_file: st.warning("Please Upload P&ID First")
        else:
            with st.spinner("Generating Valve MTO..."):
                mto_prompt = """You are a SENIOR Piping Engineer making VALVE MTO for PURCHASE. NEVER guess. If not visible write - only. Do NOT use ** stars. GROUPING MANDATORY: Group valves IDENTICAL in Type+Size+Rating+MOC+End Connection+Service. OUTPUT MARKDOWN TABLE: Sr No, Item Code, Valve Type, Line Size (NPS), Pressure Rating / Class, MOC - Body / Trim, End Connection, Service / Fluid, Valve Tags Included, Quantity (Nos), Standard / Spec, Actuation, Remarks. GD SKIP. Quantity = Count of Tags. Item Code like BV-4-150-CS-FLG. End SUMMARY Total Items, Total Qty."""
                parts=[{"text": mto_prompt}]
                for f in [mto_pid_file, mto_ds_file]:
                    if f:
                        b64,mime=compress_image(f); parts.append({"inline_data":{"mime_type":mime,"data":b64}})
                if mto_additional:
                    for f in mto_additional:
                        b64,mime=compress_image(f); parts.append({"inline_data":{"mime_type":mime,"data":b64}})
                models=["gemini-3.8-flash","gemini-3.6-flash","gemini-3.5-flash-lite"]
                done=False
                for model in models:
                    try:
                        url=f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
                        r=requests.post(url, json={"contents":[{"parts":parts}]}, timeout=120)
                        if r.status_code==200:
                            st.session_state.valve_mto_text=r.json()["candidates"][0]["content"]["parts"][0]["text"]; st.success(f"🎉 Valve MTO Ready! {model}"); done=True; break
                    except: pass
                if not done: st.error("Gemini Busy.")
    if st.session_state.valve_mto_text:
        df_mto=parse_table(st.session_state.valve_mto_text)
        if df_mto is not None:
            show_table(df_mto); st.write(f"Total Items: {len(df_mto)}")
            st.download_button("📥 DOWNLOAD EXCEL", data=df_mto.to_csv(index=False).encode(), file_name="Aditya_Valve_MTO.csv", mime="text/csv")
            st.download_button("📄 DOWNLOAD PDF", data=create_pdf(df_mto, "VALVE MTO - ADITYA"), file_name="Aditya_Valve_MTO.pdf", mime="application/pdf")
        else: st.write(clean_text(st.session_state.valve_mto_text))

with tab_pipe_mto:
    st.write("### 📏 PIPE MTO - Purchase ke liye")
    pipe_iso_file = st.file_uploader("Insert Isometric Drawing Here", type=["jpg","png","jpeg","pdf"], key="pipe_iso")
    if pipe_iso_file: st.success("✅ ISO Received!")
    pipe_line_file = st.file_uploader("Insert Line List Here", type=["jpg","png","jpeg","pdf","csv","xlsx"], key="pipe_line")
    if pipe_line_file: st.success("✅ Line List Received!")
    pipe_pid_file, pipe_additional = pid_uploader_with_plus("Insert P&ID Here - Optional", "pipe_plus", "show_pipe_add", "pipe_pid")
    pipe_pms_file = st.file_uploader("Insert PMS Here - Optional", type=["jpg","png","jpeg","pdf","csv","xlsx"], key="pipe_pms")
    if st.button("📏 GENERATE PIPE MTO", use_container_width=True):
        if not api_key: st.error("Please Enter API Key First")
        elif not pipe_iso_file: st.warning("Please Upload ISO First")
        elif not pipe_line_file: st.warning("Please Upload Line List First")
        else:
            with st.spinner("Generating Pipe MTO..."):
                pipe_mto_prompt = """You are a SENIOR Piping Engineer making PIPE MTO for PURCHASE. NEVER guess. If not visible write - only. Do NOT use ** stars. Image1=ISO MASTER Length+Fitting, Image2=Line List MASTER Size/Schedule/MOC, Image3=P&ID, Image4=PMS. PIPE: Length from ISO only, Total Length=ISO*1.05 Wastage. Weight=Total Length x Kg/m Table: 1in Sch40=2.50, 1.5in=4.05, 2in=5.44, 3in=8.63, 4in=12.80, 6in=19.00, 8in=28.20; Sch80: 1in=3.20, 2in=7.48, 3in=11.29, 4in=15.27, 6in=28.26, 8in=42.55; Sch10: 1in=1.70, 2in=3.90, 4in=8.50, 6in=12.90. FITTINGS: Count Elbow90, Elbow45, Tee, Reducer, Coupling, Union, Cap from ISO. FLANGE: 1 Joint=2 Flange, Bolt Set=Flange Pairs, Gasket=Flange Pairs. SUPPORT=Total Length/3 Round Up. OUTPUT MARKDOWN TABLE: Sr No, Item Description, Item Type, Line Number, Size (NPS), Schedule, MOC, Specification / Standard, Unit, ISO Quantity, Wastage / Allowance, Total Quantity, Weight (Kg), Remarks. GROUP Same Item. End SUMMARY Total Length, Weight, Elbow, Tee, Flange, Bolt, Gasket, Support."""
                parts=[{"text": pipe_mto_prompt}]
                for f in [pipe_iso_file, pipe_line_file, pipe_pid_file, pipe_pms_file]:
                    if f:
                        b64,mime=compress_image(f); parts.append({"inline_data":{"mime_type":mime,"data":b64}})
                if pipe_additional:
                    for f in pipe_additional:
                        b64,mime=compress_image(f); parts.append({"inline_data":{"mime_type":mime,"data":b64}})
                models=["gemini-3.8-flash","gemini-3.6-flash","gemini-3.5-flash-lite"]
                done=False
                for model in models:
                    try:
                        url=f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
                        r=requests.post(url, json={"contents":[{"parts":parts}]}, timeout=180)
                        if r.status_code==200:
                            st.session_state.pipe_mto_text=r.json()["candidates"][0]["content"]["parts"][0]["text"]; st.success(f"🎉 Pipe MTO Ready! {model}"); done=True; break
                    except: pass
                if not done: st.error("Gemini Busy.")
    if st.session_state.pipe_mto_text:
        df_pipe=parse_table(st.session_state.pipe_mto_text)
        if df_pipe is not None:
            show_table(df_pipe); st.write(f"Total Items: {len(df_pipe)}")
            st.download_button("📥 DOWNLOAD EXCEL", data=df_pipe.to_csv(index=False).encode(), file_name="Aditya_Pipe_MTO.csv", mime="text/csv")
            st.download_button("📄 DOWNLOAD PDF", data=create_pdf(df_pipe, "PIPE MTO - ADITYA"), file_name="Aditya_Pipe_MTO.pdf", mime="application/pdf")
        else: st.write(clean_text(st.session_state.pipe_mto_text))

with tab_iso:
    st.write("### 📐 ISO CHECKING - PRECISE")
    iso_pid_file, iso_additional = pid_uploader_with_plus("Insert P&ID Here", "iso_plus", "show_iso_add", "iso_pid")
    iso_drawing_file = st.file_uploader("Insert Isometric Drawing Here", type=["jpg","png","jpeg","pdf"], key="iso_drawing")
    if iso_drawing_file: st.success("✅ ISO Received!")
    iso_line_file = st.file_uploader("Insert Line List Here", type=["jpg","png","jpeg","pdf","csv","xlsx"], key="iso_line")
    iso_valve_file = st.file_uploader("Insert Valve List Here", type=["jpg","png","jpeg","pdf","csv","xlsx"], key="iso_valve")
    if st.button("📐 CHECK ISO vs P&ID - PRECISE CHECK", use_container_width=True):
        if not api_key: st.error("Please Enter API Key First")
        elif not iso_pid_file: st.warning("Please Upload P&ID First")
        elif not iso_drawing_file: st.warning("Please Upload ISO First")
        elif not iso_line_file: st.warning("Line List Compulsory hai")
        elif not iso_valve_file: st.warning("Valve List Compulsory hai")
        else:
            with st.spinner("PRECISE Checking..."):
                iso_prompt = """You are a SENIOR Piping Checker. NEVER guess. If not visible write - only. Images: 1=P&ID MASTER, 2=ISO, 3=Line List, 4=Valve List. HAR VALVE ALAG ROW. Har Valve ke liye 2 Row: (A) Valve Tag Check, (B) Valve Type+Size Check. MISSING if in List not in ISO, EXTRA if in ISO not in List. Pehle 6 General Check: Line Number, Line Size, From-To, Flow Direction, Flange/Fitting, Support/Slope/Drain. For From-To always write FROM Equipment TO Equipment, never / -. OUTPUT MARKDOWN TABLE: Sr No, Line Number, Check Point, As Per P&ID / Line List / Valve List, As Per Isometric, Status, Confidence, Remarks / Action Required. Status OK/MISMATCH/MISSING/EXTRA. Do NOT use ** stars. End SUMMARY Total, OK, MISMATCH, MISSING, EXTRA, -. APPROVED YA REJECT."""
                parts=[{"text": iso_prompt}]
                for f in [iso_pid_file, iso_drawing_file, iso_line_file, iso_valve_file]:
                    if f:
                        b64,mime=compress_image(f); parts.append({"inline_data":{"mime_type":mime,"data":b64}})
                if iso_additional:
                    for f in iso_additional:
                        b64,mime=compress_image(f); parts.append({"inline_data":{"mime_type":mime,"data":b64}})
                models=["gemini-3.8-flash","gemini-3.6-flash","gemini-3.5-flash-lite"]
                done=False
                for model in models:
                    try:
                        url=f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
                        r=requests.post(url, json={"contents":[{"parts":parts}]}, timeout=180)
                        if r.status_code==200:
                            st.session_state.iso_text=r.json()["candidates"][0]["content"]["parts"][0]["text"]; st.success(f"🎉 Checking Done! {model}"); done=True; break
                    except: pass
                if not done: st.error("Gemini Busy.")
    if st.session_state.iso_text:
        df4=parse_table(st.session_state.iso_text)
        if df4 is not None:
            show_table(df4); st.write(f"Total Checks: {len(df4)}")
            st.download_button("📥 DOWNLOAD EXCEL", data=df4.to_csv(index=False).encode(), file_name="Aditya_ISO_Checking.csv", mime="text/csv")
            st.download_button("📄 DOWNLOAD PDF", data=create_pdf(df4, "ISO CHECKING - ADITYA"), file_name="Aditya_ISO_Checking.pdf", mime="application/pdf")
        else: st.write(clean_text(st.session_state.iso_text))

with tab_inst:
    st.write("### 🎛️ STEP 1: Upload P&ID")
    inst_pid_file, inst_additional = pid_uploader_with_plus("Insert P&ID Here For Instrument List", "inst_plus", "show_inst_add", "inst_pid")
    inst_ds_file = st.file_uploader("Upload Instrument Data Sheet - Optional", type=["jpg","png","jpeg","pdf","csv","xlsx"], key="inst_ds")
    if st.button("🎛️ SHOW INSTRUMENT LIST", use_container_width=True):
        if not api_key: st.error("Please Enter API Key First")
        elif not inst_pid_file: st.warning("Please Upload P&ID First")
        else:
            with st.spinner("Extracting..."):
                inst_prompt = """You are an Instrument Engineer. Extract INSTRUMENT LIST in MARKDOWN TABLE: Sr No, Instrument Tag No, Instrument Type, Service / Fluid, Line Number / Equipment Tag, Range, Set Point / Alarm, Accuracy, Material of Construction (MOC), Power Supply, Orifice Size (mm), Control Valve Opening (%), Calculation Basis, Remarks. If Data Sheet given CALCULATE Orifice d=12.7*sqrt(Q/(C*sqrt(DeltaP/rho))) C=0.61, Opening=(Actual/Max)*100. If not given write -. GD SKIP. Only PT,TT,FT,LT,PIC,TIC,FIC,LIC,PG,TG,LG,PS,TS,FS,LS,PSV,PCV. Do NOT use ** stars."""
                parts=[{"text": inst_prompt}]
                for f in [inst_pid_file, inst_ds_file]:
                    if f:
                        b64,mime=compress_image(f); parts.append({"inline_data":{"mime_type":mime,"data":b64}})
                if inst_additional:
                    for f in inst_additional:
                        b64,mime=compress_image(f); parts.append({"inline_data":{"mime_type":mime,"data":b64}})
                models=["gemini-3.6-flash","gemini-3.8-flash","gemini-3.5-flash-lite"]
                done=False
                for model in models:
                    try:
                        url=f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
                        r=requests.post(url, json={"contents":[{"parts":parts}]}, timeout=120)
                        if r.status_code==200:
                            st.session_state.inst_text=r.json()["candidates"][0]["content"]["parts"][0]["text"]; st.success(f"🎉 Found! {model}"); done=True; break
                    except: pass
                if not done: st.error("Gemini Busy.")
    if st.session_state.inst_text:
        df5=parse_table(st.session_state.inst_text)
        if df5 is not None:
            show_table(df5); st.write(f"Total Instruments: {len(df5)}")
            st.download_button("📥 DOWNLOAD EXCEL", data=df5.to_csv(index=False).encode(), file_name="Aditya_Instrument_List.csv", mime="text/csv")
            st.download_button("📄 DOWNLOAD PDF", data=create_pdf(df5, "INSTRUMENT LIST - ADITYA"), file_name="Aditya_Instrument_List.pdf", mime="application/pdf")
        else: st.write(clean_text(st.session_state.inst_text))

with tab_calc:
    st.write("### 🧮 AUTO CALCULATION - 100% Accurate - Bina AI ke - Python Formula se")
    calc_type = st.selectbox("Kya Calculate Karna Hai?", ["Pipe Size from Flow", "Pipe Weight + Length", "Pump Head + Power", "Pressure Drop + Velocity", "Tank Volume", "Valve Cv"])
    if calc_type == "Pipe Size from Flow":
        mass = st.number_input("Mass Flow (kg/hr)", value=10000.0)
        rho = st.number_input("Density (kg/m3) - Water 1000, Toluene 867", value=1000.0)
        fluid = st.selectbox("Fluid Type", ["Liquid", "Steam", "Gas"])
        Q = mass / (rho*3600) if rho>0 else 0
        V_des = 1.5 if fluid=="Liquid" else 20 if fluid=="Steam" else 15
        import math
        D = math.sqrt(4*Q/(3.1416*V_des)) if Q>0 else 0
        D_inch = D*39.37
        st.success(f"Volumetric Flow Q = {Q:.5f} m3/s | Design Velocity = {V_des} m/s | Calculated Dia = {D*1000:.1f} mm = {D_inch:.2f} inch")
        st.info("Nearest Standard NPS: 0.5, 0.75, 1, 1.5, 2, 3, 4, 6, 8, 10 inch me se bada wala lo.")
        calc_df = pd.DataFrame([["Pipe Size", f"{D_inch:.2f} inch", f"Q={Q:.5f} m3/s, V={V_des} m/s"]], columns=["Calculation","Result","Basis"])
        st.dataframe(calc_df, use_container_width=True)
        st.download_button("📄 DOWNLOAD CALC PDF", data=create_pdf(calc_df, "PIPE SIZE CALC - ADITYA"), file_name="Pipe_Size_Calc.pdf", mime="application/pdf")
    elif calc_type == "Pipe Weight + Length":
        length = st.number_input("ISO Length (Meter)", value=12.5)
        size = st.selectbox("Pipe Size", ["1 inch","1.5 inch","2 inch","3 inch","4 inch","6 inch","8 inch"])
        sch = st.selectbox("Schedule", ["Sch 10","Sch 40","Sch 80"])
        wt_table = {("1 inch","Sch 40"):2.50, ("1.5 inch","Sch 40"):4.05, ("2 inch","Sch 40"):5.44, ("3 inch","Sch 40"):8.63, ("4 inch","Sch 40"):12.80, ("6 inch","Sch 40"):19.00, ("8 inch","Sch 40"):28.20, ("1 inch","Sch 80"):3.20, ("2 inch","Sch 80"):7.48, ("3 inch","Sch 80"):11.29, ("4 inch","Sch 80"):15.27, ("6 inch","Sch 80"):28.26, ("8 inch","Sch 80"):42.55, ("1 inch","Sch 10"):1.70, ("2 inch","Sch 10"):3.90, ("4 inch","Sch 10"):8.50, ("6 inch","Sch 10"):12.90}
        kgm = wt_table.get((size,sch), 12.80)
        total_len = length*1.05
        weight = total_len*kgm
        support = int(length/3)+1 if length%3!=0 else int(length/3)
        st.success(f"Total Length with 5% Wastage = {total_len:.2f} Meter | Kg/m = {kgm} | Total Weight = {weight:.1f} Kg | Supports = {support} Nos")
        calc_df = pd.DataFrame([["Pipe Length", f"{total_len:.2f} m", "ISO + 5% Wastage"], ["Pipe Weight", f"{weight:.1f} Kg", f"{total_len:.2f} x {kgm}"], ["Supports", f"{support} Nos", "Length / 3"]], columns=["Item","Result","Formula"])
        st.dataframe(calc_df, use_container_width=True)
        st.download_button("📄 DOWNLOAD CALC PDF", data=create_pdf(calc_df, "PIPE WEIGHT CALC - ADITYA"), file_name="Pipe_Weight_Calc.pdf", mime="application/pdf")
    elif calc_type == "Pump Head + Power":
        dp = st.number_input("Discharge Pressure (bar)", value=8.0)
        sp = st.number_input("Suction Pressure (bar)", value=2.0)
        sg = st.number_input("Specific Gravity", value=1.0)
        mflow = st.number_input("Mass Flow (kg/hr)", value=10000.0)
        head = (dp-sp)*10.2/sg if sg>0 else 0
        power = (mflow/3600*head*9.81)/0.65 if head>0 else 0
        st.success(f"Pump Head = {head:.1f} Meter | Pump Power = {power:.2f} kW")
        calc_df = pd.DataFrame([["Head", f"{head:.1f} m", f"({dp}-{sp})*10.2/{sg}"], ["Power", f"{power:.2f} kW", "Q*Head*9.81/0.65"]], columns=["Item","Result","Formula"])
        st.dataframe(calc_df, use_container_width=True)
        st.download_button("📄 DOWNLOAD CALC PDF", data=create_pdf(calc_df, "PUMP CALC - ADITYA"), file_name="Pump_Calc.pdf", mime="application/pdf")
    elif calc_type == "Pressure Drop + Velocity":
        import math
        qm = st.number_input("Mass Flow (kg/hr)", value=10000.0)
        rho2 = st.number_input("Density", value=1000.0)
        dia_in = st.number_input("Pipe ID (inch)", value=4.0)
        dia_m = dia_in*0.0254
        area = 3.1416*(dia_m/2)**2
        Q2 = qm/(rho2*3600) if rho2>0 else 0
        V = Q2/area if area>0 else 0
        f = 0.02
        dP = (f*100*rho2*V*V)/(2*dia_m*100000) if dia_m>0 else 0
        status = "OK - SAFE" if V<=3 else "HIGH VELOCITY - NOT OK"
        st.success(f"Actual Velocity = {V:.2f} m/s - {status} | Pressure Drop = {dP:.3f} bar / 100m")
        calc_df = pd.DataFrame([["Velocity", f"{V:.2f} m/s", status], ["Pressure Drop", f"{dP:.3f} bar/100m", "Darcy Formula"]], columns=["Item","Result","Remarks"])
        st.dataframe(calc_df, use_container_width=True)
        st.download_button("📄 DOWNLOAD CALC PDF", data=create_pdf(calc_df, "PRESSURE DROP CALC - ADITYA"), file_name="PressureDrop_Calc.pdf", mime="application/pdf")
    elif calc_type == "Tank Volume":
        import math
        dia_t = st.number_input("Tank Dia (Meter)", value=2.0)
        h_t = st.number_input("Tank Height (Meter)", value=3.0)
        vol = 3.1416*(dia_t/2)**2*h_t*1000
        st.success(f"Tank Volume = {vol:.0f} Liters = {vol/1000:.2f} m3")
        calc_df = pd.DataFrame([["Tank Volume", f"{vol:.0f} Liters", f"3.14*(D/2)^2*H*1000"]], columns=["Item","Result","Formula"])
        st.dataframe(calc_df, use_container_width=True)
        st.download_button("📄 DOWNLOAD CALC PDF", data=create_pdf(calc_df, "TANK VOLUME CALC - ADITYA"), file_name="Tank_Calc.pdf", mime="application/pdf")
    elif calc_type == "Valve Cv":
        import math
        q_gpm = st.number_input("Flow Q (GPM)", value=100.0)
        dp_psi = st.number_input("Pressure Drop Delta P (psi)", value=5.0)
        cv = q_gpm / math.sqrt(dp_psi) if dp_psi>0 else 0
        st.success(f"Valve Cv = {cv:.1f}")
        st.info("Cv se Valve Size select karte hai. Bada Cv = Bada Valve.")
        calc_df = pd.DataFrame([["Valve Cv", f"{cv:.1f}", f"Q / sqrt(Delta P) = {q_gpm}/sqrt({dp_psi})"]], columns=["Item","Result","Formula"])
        st.dataframe(calc_df, use_container_width=True)
        st.download_button("📄 DOWNLOAD CALC PDF", data=create_pdf(calc_df, "VALVE Cv CALC - ADITYA"), file_name="Valve_Cv_Calc.pdf", mime="application/pdf")

st.markdown("---")
st.markdown("<p style='text-align:center; color:#8B949E; font-size:13px;'>Piping Document Software | Developed by ADITYA</p>", unsafe_allow_html=True)
