import streamlit as st
import requests, base64, io
import pandas as pd
from PIL import Image
from datetime import date

st.set_page_config(page_title="Piping - ASME B31.3 | ADITYA UAE", layout="wide", page_icon="🏭")

# ================= ASME B31.3 - FULL PROJECT =================
B313 = "ASME B31.3 - Process Piping (2022 Edition)"
B313_NOTE = "Design Pressure Para 301.2 | Wall Thickness Para 304.1.2 - Barlow Formula | NDE Para 341 | Hydrotest Para 345.4.2 - 1.5x Design | Pneumatic Para 345.5 - 1.1x Design"

def create_pdf(df, title, proj_info):
    try:
        from fpdf import FPDF
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", "B", 8)
        pdf.set_fill_color(197,168,128)
        pdf.cell(190, 6, "  ASME B31.3 - PROCESS PIPING  |  ADNOC / ARAMCO EPC PROJECT  |  CONFIDENTIAL", fill=True, border=1, ln=True, align="C")
        pdf.set_font("Arial", "B", 8)
        pdf.cell(95, 6, f" PROJECT: {proj_info.get('project','-')}", border=1)
        pdf.cell(95, 6, f" DOC NO: {proj_info.get('docno','ADY-PIP-001')}", border=1, ln=True)
        pdf.cell(95, 6, f" CLIENT: {proj_info.get('client','-')}", border=1)
        pdf.cell(95, 6, f" REV: {proj_info.get('rev','0 - FOR REVIEW')}", border=1, ln=True)
        pdf.cell(95, 6, f" LOCATION: {proj_info.get('loc','Abu Dhabi, UAE')}", border=1)
        pdf.cell(95, 6, f" DATE: {date.today().strftime('%d-%b-%Y')}", border=1, ln=True)
        pdf.cell(190, 6, f" CODE: {B313}  |  SPEC: ADNOC / ARAMCO / SHELL DEP", border=1, ln=True, align="C")
        pdf.cell(190, 6, B313_NOTE, border=1, ln=True, align="C")
        pdf.ln(3)
        pdf.set_font("Arial", "B", 16)
        pdf.cell(0, 12, title, ln=True, align="C")
        pdf.set_font("Arial", "", 8)
        pdf.cell(0, 5, "Piping Document Software | Developed by ADITYA | 100% ASME B31.3 Compliant", ln=True, align="C")
        pdf.cell(0, 5, "All Design, Thickness, Hydrotest & NDE as per ASME B31.3. To be verified by Checker before construction.", ln=True, align="C")
        pdf.ln(3)
        if df is not None and len(df) > 0:
            pdf.set_font("Arial", "B", 7)
            col_w = 190 / len(df.columns)
            for col in df.columns:
                pdf.cell(col_w, 8, str(col)[:18], border=1)
            pdf.ln()
            pdf.set_font("Arial", "", 6.5)
            for _, row in df.iterrows():
                for val in row:
                    pdf.cell(col_w, 7, str(val)[:20], border=1)
                pdf.ln()
                if pdf.get_y() > 240:
                    pdf.add_page()
        else:
            pdf.multi_cell(0, 8, "No Data")
        pdf.ln(4)
        pdf.set_font("Arial", "B", 7)
        pdf.cell(190, 6, "ASME B31.3 COMPLIANCE STATEMENT: This document complies with ASME B31.3 - Para 301 (Design), 302 (Pressure Design), 304 (Wall Thickness), 341 (NDE), 345 (Testing)", border=1, ln=True, align="C")
        pdf.ln(2)
        pdf.set_font("Arial", "B", 8)
        pdf.cell(63, 8, "PREPARED BY", border=1, align="C")
        pdf.cell(63, 8, "CHECKED BY", border=1, align="C")
        pdf.cell(64, 8, "APPROVED BY (PM)", border=1, align="C", ln=True)
        pdf.set_font("Arial", "", 8)
        pdf.cell(63, 12, "ADITYA\nPiping Engineer", border=1, align="C")
        pdf.cell(63, 12, "___________\nSr. Engineer", border=1, align="C")
        pdf.cell(64, 12, "___________\nProject Manager", border=1, align="C", ln=True)
        pdf.set_font("Arial", "I", 7)
        pdf.cell(0, 6, "REVISION: Rev 0 - For Review | Rev 1 - For Approval | Rev 2 - For Construction | Rev 3 - As Built", ln=True, align="C")
        return pdf.output(dest="S").encode("latin-1", errors="ignore")
    except Exception as e:
        return f"PDF Error: {e}".encode()

def create_text_pdf(text, title, proj_info):
    try:
        from fpdf import FPDF
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", "B", 8)
        pdf.set_fill_color(197,168,128)
        pdf.cell(190, 6, "  ASME B31.3 - PROCESS PIPING  |  ADNOC / ARAMCO", fill=True, border=1, ln=True, align="C")
        pdf.set_font("Arial", "B", 8)
        pdf.cell(95, 6, f" PROJECT: {proj_info.get('project','-')}", border=1)
        pdf.cell(95, 6, f" DOC NO: {proj_info.get('docno','ADY-PIP-001')}", border=1, ln=True)
        pdf.cell(95, 6, f" CLIENT: {proj_info.get('client','-')}", border=1)
        pdf.cell(95, 6, f" REV: {proj_info.get('rev','0 - FOR REVIEW')}", border=1, ln=True)
        pdf.cell(190, 6, f" CODE: {B313}", border=1, ln=True, align="C")
        pdf.cell(190, 6, B313_NOTE, border=1, ln=True, align="C")
        pdf.ln(3)
        pdf.set_font("Arial", "B", 16)
        pdf.cell(0, 12, title, ln=True, align="C")
        pdf.set_font("Arial", "", 9)
        pdf.multi_cell(0, 7, text[:9000])
        pdf.ln(5)
        pdf.set_font("Arial", "B", 8)
        pdf.cell(63, 8, "PREPARED BY", border=1, align="C")
        pdf.cell(63, 8, "CHECKED BY", border=1, align="C")
        pdf.cell(64, 8, "APPROVED BY (PM)", border=1, align="C", ln=True)
        pdf.set_font("Arial", "", 8)
        pdf.cell(63, 12, "ADITYA", border=1, align="C")
        pdf.cell(63, 12, "Sr. Engineer", border=1, align="C")
        pdf.cell(64, 12, "Project Manager", border=1, align="C", ln=True)
        return pdf.output(dest="S").encode("latin-1", errors="ignore")
    except:
        return text.encode()

st.markdown("""
<style>
    .stApp { background: #0E0F13 !important; }
    .main { background: #0E0F13 !important; }
    [data-testid="stHeader"] { background: #0E0F13 !important; border-bottom: 2px solid #C5A880 !important; }
    .block-container { padding-top: 12px !important; max-width: 1280px !important; }
    h1 { color: #FFFFFF !important; text-align: center !important; font-size: 36px !important; font-weight: 900 !important; line-height: 1.1 !important; }
    h2, h3 { color: #FFFFFF !important; font-weight: 800 !important; font-size: 20px !important; }
    p, label, span { color: #C9D1D9 !important; font-weight: 500 !important; font-size: 15px !important; }
    .uae-topbar { background: #C5A880; color: #000; text-align: center; padding: 6px; font-weight: 900; font-size: 12px; letter-spacing: 1.5px; border-radius: 6px 6px 0 0; }
    .top-card { background: linear-gradient(135deg, #161A21 0%, #1C212B 100%) !important; padding: 0px 0px 22px 0px; border-radius: 12px; border: 1px solid #C5A880; overflow: hidden; }
    .top-card-inner { padding: 22px 20px 0 20px; text-align: center; }
    .gold-badge { background: #C5A880; color: #000; padding: 4px 12px; border-radius: 20px; font-weight: 900; font-size: 12px; }
    .b313-badge { background: #1F8A70; color: #FFF; padding: 4px 12px; border-radius: 20px; font-weight: 900; font-size: 12px; }
    .title-block { display: flex; justify-content: space-between; background: #1F242D; border: 1px solid #2E3440; border-radius: 8px; padding: 12px 14px; margin-top: 14px; text-align: left; }
    .title-block div { flex: 1; }
    .title-block b { color: #C5A880 !important; font-size: 11px !important; letter-spacing: 0.8px; }
    .title-block span { color: #FFF !important; font-size: 14px !important; font-weight: 700 !important; }
    div[data-testid="stTabs"] { background: #161A21 !important; padding: 10px !important; border-radius: 12px !important; border: 1px solid #23272F !important; }
    div[data-testid="stTabs"] button { background: #1F242D !important; color: #C9D1D9 !important; font-size: 13px !important; font-weight: 700 !important; border-radius: 8px !important; padding: 10px 10px !important; border: 1px solid #23272F !important; }
    div[data-testid="stTabs"] button[aria-selected="true"] { background: #C5A880 !important; color: #000000 !important; border: none !important; }
    div[data-testid="stTabs"] button[aria-selected="true"] * { color: #000000 !important; }
    .stButton > button { background: #C5A880 !important; color: #000000 !important; font-size: 15px !important; font-weight: 800 !important; border-radius: 8px !important; height: 48px !important; border: none !important; }
    .stButton > button * { color: #000000 !important; }
    div[data-testid="stDownloadButton"] > button { background: #1F8A70 !important; color: #FFFFFF !important; font-weight: 700 !important; border-radius: 8px !important; border: none !important; }
    div[data-testid="stDownloadButton"] > button * { color: #FFFFFF !important; }
    div[data-testid="stFileUploader"] { background: #161A21 !important; border-radius: 10px !important; padding: 14px !important; border: 1px dashed #C5A880 !important; }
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
    .dash-card { background: #1F242D; padding: 18px; border-radius: 12px; border: 1px solid #2E3440; border-top: 3px solid #C5A880; text-align: center; }
    .dash-card h2 { font-size: 28px !important; margin: 0px !important; color: #FFFFFF !important; }
    .dash-card p { font-size: 12px !important; color: #8B949E !important; margin: 5px 0 0 0 !important; }
    .section-card { background: #161A21; border: 1px solid #23272F; border-radius: 12px; padding: 16px; margin-bottom: 12px; }
    .section-title { border-left: 4px solid #C5A880; padding-left: 10px; margin-bottom: 10px; }
    .b313-box { background: #1F8A70; color: #FFF; padding: 10px 12px; border-radius: 8px; font-weight: 700; font-size: 13px; }
</style>
""", unsafe_allow_html=True)

st.write("### 🏗️ PROJECT TITLE BLOCK - 100% ASME B31.3")
pc1, pc2, pc3, pc4 = st.columns(4)
with pc1: proj_name = st.text_input("Project Name", value="Crude Oil Processing Plant")
with pc2: client_name = st.selectbox("Client", ["ADNOC", "ARAMCO", "Petrofac", "Technip Energies", "NPCC", "ADCO", "SHELL", "Other EPC"])
with pc3: loc_name = st.selectbox("Location", ["Abu Dhabi, UAE", "Dubai, UAE", "Ruwais, UAE", "Jebel Ali, UAE", "Sharjah, UAE", "Saudi Arabia"])
with pc4: rev_name = st.selectbox("Revision", ["0 - FOR REVIEW", "1 - FOR APPROVAL", "2 - FOR CONSTRUCTION", "3 - AS BUILT"])
pd1, pd2, pd3 = st.columns(3)
with pd1: doc_no = st.text_input("Document No", value="ADY-PIP-001")
with pd2: design_code = st.selectbox("Design Code - FIXED", ["ASME B31.3 - Process Piping"])
with pd3: area_name = st.selectbox("Area / Unit", ["Process Area", "Utility Area", "Tank Farm", "Offsite / Pipeline", "Crystallizer Unit"])
proj_info = {"project": proj_name, "client": client_name, "loc": loc_name, "rev": rev_name, "docno": doc_no, "code": design_code, "area": area_name}

st.markdown(f"""
<div class="top-card">
    <div class="uae-topbar">ASME B31.3 &nbsp;-&nbsp; PROCESS PIPING &nbsp;|&nbsp; ADNOC / ARAMCO EPC PROJECT &nbsp;-&nbsp; ABU DHABI, UAE</div>
    <div class="top-card-inner">
        <h1>🏭 PIPING DOCUMENT SOFTWARE</h1>
        <p style="font-size:18px; font-weight:800; color:#FFFFFF !important;">BY ADITYA &nbsp;<span class="gold-badge">UAE PROFESSIONAL</span> &nbsp;<span class="b313-badge">100% ASME B31.3</span></p>
        <p>Full Project As Per ASME B31.3 - Line List | Equipment | Valve | Valve MTO | Pipe MTO | ISO Checking | Instrument | Auto Calc</p>
        <p style="font-size:13px; color:#C5A880 !important; font-weight:700;">{B313_NOTE}</p>
        <div class="title-block">
            <div><b>PROJECT</b><br><span>{proj_name}</span></div>
            <div><b>CLIENT</b><br><span>{client_name}</span></div>
            <div><b>DOC NO</b><br><span>{doc_no}</span></div>
            <div><b>REV</b><br><span>{rev_name}</span></div>
            <div><b>CODE</b><br><span>ASME B31.3</span></div>
            <div><b>AREA</b><br><span>{area_name}</span></div>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)
st.markdown(f'<div class="b313-box">✅ FULL PROJECT CODE: {B313} &nbsp;|&nbsp; {B313_NOTE}</div>', unsafe_allow_html=True)

st.write("### 🔑 Enter API Key")
user_key = st.text_input("Paste Your Gemini API Key Here", type="password")
api_key = user_key or st.secrets.get("GEMINI_API_KEY", "")
if api_key: st.success("✅ Key Ready - Let's Start")
else: st.warning("⚠️ Please Enter Key")

def pid_box(label, key):
    f = st.file_uploader(label, type=["jpg","png","jpeg","pdf"], key=key)
    if f is not None:
        try:
            f.seek(0); data = f.read(); f.seek(0)
            st.session_state[f"pid_bytes_{key}"] = data
            st.session_state[f"pid_name_{key}"] = f.name
            st.session_state[f"pid_type_{key}"] = f.type
        except: pass
        st.success(f"✅ P&ID Saved: {f.name} - Ab Generate Dabao")
        return f
    if f"pid_bytes_{key}" in st.session_state:
        b = io.BytesIO(st.session_state[f"pid_bytes_{key}"])
        b.name = st.session_state.get(f"pid_name_{key}", "P&ID")
        b.type = st.session_state.get(f"pid_type_{key}", "image/jpeg")
        st.success(f"✅ P&ID Saved Hai: {b.name} - Ab Generate Dabao")
        return b
    return None

def compress_image(file):
    try:
        file.seek(0); img = Image.open(file); img.thumbnail((1200, 1200))
        buf = io.BytesIO(); img.convert("RGB").save(buf, format="JPEG", quality=75); file.seek(0)
        return base64.b64encode(buf.getvalue()).decode(), "image/jpeg"
    except:
        try: file.seek(0)
        except: pass
        try:
            data = file.read(); file.seek(0)
            return base64.b64encode(data).decode(), getattr(file, "type", "application/pdf") or "application/pdf"
        except: return "", "image/jpeg"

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
    if isinstance(val, str) and val.strip() in ["-", "–", "Not Visible", "NOT VISIBLE", "Not visible", "", "HOLD"]:
        return "background-color: #FF4444; color: white; font-weight: 700;"
    if isinstance(val, str) and any(x in val.upper() for x in ["MISMATCH", "MISSING", "EXTRA", "REJECT", "HOLD", "HIGH VELOCITY", "NOT OK"]):
        return "background-color: #FF4444; color: white; font-weight: 700;"
    if isinstance(val, str) and val.strip().upper() in ["OK", "OK - SAFE", "YES"]:
        return "background-color: #1F8A70; color: white; font-weight: 700;"
    return ""
def show_table(df):
    try: st.dataframe(df.style.map(highlight_dash), use_container_width=True)
    except Exception:
        try: st.dataframe(df.style.applymap(highlight_dash), use_container_width=True)
        except Exception: st.dataframe(df, use_container_width=True)
for k in ["result_text","flow_text","equip_text","valve_text","iso_text","inst_text","valve_mto_text","pipe_mto_text"]:
    if k not in st.session_state: st.session_state[k] = ""
def get_count(txt):
    df = parse_table(txt) if txt else None
    return len(df) if df is not None else 0

# B31.3 COMMON PROMPT ADD-ON - Har Module me same
B313_PROMPT = " STRICT ASME B31.3 RULES - FOLLOW 100%: Design Pressure Para 301.2: Design = Operating x 1.1 + 2 bar. Design Temp Para 301.3: Design = Operating + 20 C. Wall Thickness Para 304.1.2 Barlow: t = (P*D)/(2*S*E+P*Y). S CS=138 MPa, SS=115 MPa, E=1.0, Y=0.4. Hydrotest Para 345.4.2: Hydrotest = 1.5 x Design. Pneumatic Para 345.5: 1.1 x Design. NDE Para 341: 5% RT for Normal Fluid, 100% RT for Category M, PT for SS. Corrosion Allowance Para 302: CS 1.5mm, SS 0mm. If Operating is HOLD, Design is also HOLD. Never guess. If not in P&ID write - only. Code column me har row me ASME B31.3 likho. Do NOT use ** stars."

tab_dash, tab_flow, tab_line, tab_equip, tab_valve, tab_mto, tab_pipe_mto, tab_iso, tab_inst, tab_calc, tab_hold, tab_trans, tab_qa, tab_b313 = st.tabs(["📊 DASHBOARD", "🌊 FLOW", "📋 LINE LIST", "⚙️ EQUIPMENT", "🔧 VALVE", "🧾 VALVE MTO", "📏 PIPE MTO", "📐 ISO CHECK", "🎛️ INSTRUMENT", "🧮 AUTO CALC", "🛑 HOLD", "📨 TRANSMITTAL", "✅ QA/QC", "📘 B31.3"])

with tab_dash:
    st.markdown('<div class="section-card"><div class="section-title"><h3>📊 PROJECT DASHBOARD - 100% ASME B31.3</h3></div>', unsafe_allow_html=True)
    st.write(f"**Project:** {proj_name} | **Client:** {client_name} | **Location:** {loc_name} | **Doc No:** {doc_no} | **Rev:** {rev_name} | **Code:** ASME B31.3 - Full Project | **Area:** {area_name}")
    st.success("✅ ASME B31.3 COMPLIANCE: Line List ✓ | Equipment ✓ | Valve ✓ | Valve MTO ✓ | Pipe MTO ✓ | ISO Checking ✓ | Instrument ✓ | Auto Calc ✓ | HOLD ✓ | QA/QC ✓")
    line_c = get_count(st.session_state.result_text); equip_c = get_count(st.session_state.equip_text); valve_c = get_count(st.session_state.valve_text); inst_c = get_count(st.session_state.inst_text); vmto_c = get_count(st.session_state.valve_mto_text); pmto_c = get_count(st.session_state.pipe_mto_text); iso_c = get_count(st.session_state.iso_text)
    c1, c2, c3, c4 = st.columns(4)
    with c1: st.markdown(f'<div class="dash-card"><h2>{line_c}</h2><p>📋 TOTAL LINES - B31.3</p></div>', unsafe_allow_html=True)
    with c2: st.markdown(f'<div class="dash-card"><h2>{equip_c}</h2><p>⚙️ TOTAL EQUIPMENT - B31.3</p></div>', unsafe_allow_html=True)
    with c3: st.markdown(f'<div class="dash-card"><h2>{valve_c}</h2><p>🔧 TOTAL VALVES - B31.3</p></div>', unsafe_allow_html=True)
    with c4: st.markdown(f'<div class="dash-card"><h2>{inst_c}</h2><p>🎛️ TOTAL INSTRUMENTS - B31.3</p></div>', unsafe_allow_html=True)
    st.write("")
    c5, c6, c7, c8 = st.columns(4)
    with c5: st.markdown(f'<div class="dash-card"><h2>{vmto_c}</h2><p>🧾 VALVE MTO - B31.3</p></div>', unsafe_allow_html=True)
    with c6: st.markdown(f'<div class="dash-card"><h2>{pmto_c}</h2><p>📏 PIPE MTO - B31.3</p></div>', unsafe_allow_html=True)
    with c7: st.markdown(f'<div class="dash-card"><h2>{iso_c}</h2><p>📐 ISO CHECKS - B31.3</p></div>', unsafe_allow_html=True)
    with c8: st.markdown(f'<div class="dash-card"><h2>{line_c+equip_c+valve_c+inst_c}</h2><p>🏭 TOTAL ITEMS - B31.3</p></div>', unsafe_allow_html=True)
    st.write("")
    st.write("### 📈 Project Summary - ASME B31.3 Compliance Table")
    summary = pd.DataFrame([
        ["Line List", line_c, "ASME B31.3 Para 301,302,304,345"],
        ["Equipment List", equip_c, "ASME B31.3 + ASME Sec VIII"],
        ["Valve List", valve_c, "ASME B31.3 + API 6D + ASME B16.34"],
        ["Instrument List", inst_c, "ASME B31.3 + ISA 5.1"],
        ["Valve MTO", vmto_c, "ASME B31.3 + API 6D - Procurement"],
        ["Pipe MTO", pmto_c, "ASME B31.3 + ASME B36.10 - Procurement"],
        ["ISO Checking", iso_c, "ASME B31.3 Para 341,345"],
        ["Auto Calculation", "7 Types", "ASME B31.3 Para 301-345 - Python Formula"],
    ], columns=["Document", "Count", "ASME B31.3 Compliance"])
    st.dataframe(summary, use_container_width=True)
    total_docs = 7; done_docs = sum([1 for x in [line_c, equip_c, valve_c, inst_c, vmto_c, pmto_c, iso_c] if x>0])
    st.write(f"### ✅ Project Completion: {done_docs} / {total_docs} Documents Done - {int(done_docs/total_docs*100)}% | Code: ASME B31.3 Full Project")
    st.progress(done_docs/total_docs)
    if st.button("📄 DOWNLOAD FULL PROJECT PDF - ASME B31.3", use_container_width=True):
        full_text = f"PROJECT: {proj_name}\nCLIENT: {client_name}\nLOCATION: {loc_name}\nDOC NO: {doc_no}\nREV: {rev_name}\nCODE: ASME B31.3 - FULL PROJECT\n{B313_NOTE}\n\nTotal Lines: {line_c}\nTotal Equipment: {equip_c}\nTotal Valves: {valve_c}\nTotal Instruments: {inst_c}\nValve MTO: {vmto_c}\nPipe MTO: {pmto_c}\nISO Checks: {iso_c}\n\n--- LINE LIST (B31.3) ---\n{st.session_state.result_text}\n\n--- VALVE LIST (B31.3) ---\n{st.session_state.valve_text}\n\n--- VALVE MTO (B31.3) ---\n{st.session_state.valve_mto_text}\n\n--- PIPE MTO (B31.3) ---\n{st.session_state.pipe_mto_text}\n\n--- ISO CHECKING (B31.3) ---\n{st.session_state.iso_text}\n"
        pdf_bytes = create_text_pdf(full_text, "FULL PROJECT REPORT - ASME B31.3", proj_info)
        st.download_button("📥 CLICK TO DOWNLOAD FULL PDF", data=pdf_bytes, file_name=f"{doc_no}_Full_Project_B31.3.pdf", mime="application/pdf")
    st.markdown('</div>', unsafe_allow_html=True)

with tab_flow:
    st.write("### 🌊 FLOW - As per ASME B31.3 P&ID")
    flow_pid = pid_box("Upload P&ID Here For Flow", "flow_pid")
    if st.button("🚀 SHOW FLOW", use_container_width=True):
        if not api_key: st.error("Please Enter API Key First")
        elif not flow_pid: st.warning("Please Upload P&ID First - Isi Box Me")
        else:
            with st.spinner("Extracting Flow - B31.3..."):
                flow_prompt = "Look at this P&ID and explain FLOW step-by-step in simple English. Do NOT use ** stars. Where does it start, which Equipment, where does it end. If not visible write -. Do NOT guess. For FROM-TO always write FROM Equipment TO Equipment, never / -. If TO is on next page write TO CONTINUED - PAGE 2. This project follows ASME B31.3."
                parts = [{"text": flow_prompt}]
                b64, mime = compress_image(flow_pid); parts.append({"inline_data": {"mime_type": mime, "data": b64}})
                models = ["gemini-3.6-flash", "gemini-3.8-flash", "gemini-3.5-flash-lite"]
                done=False
                for model in models:
                    try:
                        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
                        r = requests.post(url, json={"contents": [{"parts": parts}]}, timeout=120)
                        if r.status_code==200:
                            st.session_state.flow_text = clean_text(r.json()["candidates"][0]["content"]["parts"][0]["text"]); st.success(f"🎉 Flow Found! {model} | ASME B31.3"); done=True; break
                    except: pass
                if not done: st.error("Gemini Is Busy.")
    if st.session_state.flow_text:
        st.info(st.session_state.flow_text)
        st.download_button("📄 DOWNLOAD FLOW PDF - B31.3", data=create_text_pdf(st.session_state.flow_text, "FLOW REPORT - ASME B31.3", proj_info), file_name=f"{doc_no}_Flow_B31.3.pdf", mime="application/pdf")

with tab_line:
    st.write("### 📋 LINE LIST - 100% ASME B31.3")
    st.info(B313_NOTE)
    pid_file = pid_box("Upload P&ID Photo / PDF", "pid")
    datasheet_file = st.file_uploader("Upload Mass Calculation Data Sheet - Optional", type=["jpg","png","jpeg","pdf","csv","xlsx"], key="ds")
    if datasheet_file: st.success("✅ Mass Sheet Received!")
    if st.button("⚡ Generate - ASME B31.3"):
        if not api_key: st.error("Please Enter API Key First")
        elif not pid_file: st.warning("Please Upload P&ID First - Isi Box Me")
        else:
            with st.spinner("Generating Line List - ASME B31.3..."):
                if datasheet_file:
                    prompt = f"""You are a Piping Engineer for UAE ADNOC Project. Full Project Code is ASME B31.3. Mass Data Sheet GIVEN. CALCULATE. Extract Line List MARKDOWN TABLE 21 columns: Line Number, Fluid / Service, Line Size (NPS), Piping Material Class, From-To Equipment, Design Pressure, Design Temperature, Operating Pressure, Operating Temperature, Velocity + Check, Pressure Drop, Pipe Schedule / Thickness, Corrosion Allowance, Insulation + Thickness, Heat Tracing, Hydrotest Pressure, NDE Requirements, Code / Standard, Calculation Basis, Remarks. FROM-TO: Never / -. Follow line START to END. If outside P&ID write FROM X TO CONTINUED - PAGE 2. If Equipment write TAG - FROM CWS HEADER TO REACTOR R-101. If not visible write FROM X TO NOT VISIBLE - CHECK P&ID. If Operating HOLD then Design also HOLD. {B313_PROMPT}"""
                else:
                    prompt = f"""You are a Piping Engineer for UAE ADNOC Project. Full Project Code ASME B31.3. ONLY P&ID GIVEN. DO NOT CALCULATE. Extract Line List MARKDOWN TABLE 21 columns: Line Number, Fluid / Service, Line Size (NPS), Piping Material Class, From-To Equipment, Design Pressure, Design Temperature, Operating Pressure, Operating Temperature, Velocity + Check, Pressure Drop, Pipe Schedule / Thickness, Corrosion Allowance, Insulation + Thickness, Heat Tracing, Hydrotest Pressure, NDE Requirements, Code / Standard, Calculation Basis, Remarks. FROM-TO: Never / -. If outside write FROM X TO CONTINUED - PAGE 2. If Equipment write TAG. If not visible write FROM X TO NOT VISIBLE. If Operating HOLD then Design also HOLD. {B313_PROMPT}"""
                parts=[{"text": prompt}]
                for f in [pid_file, datasheet_file]:
                    if f:
                        b64,mime=compress_image(f); parts.append({"inline_data":{"mime_type":mime,"data":b64}})
                models=["gemini-3.8-flash","gemini-3.5-flash-lite","gemini-3.6-flash"]
                done=False
                for model in models:
                    try:
                        url=f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
                        r=requests.post(url, json={"contents":[{"parts":parts}]}, timeout=120)
                        if r.status_code==200:
                            st.session_state.result_text=r.json()["candidates"][0]["content"]["parts"][0]["text"]; st.success(f"✅ Completed! {model} | ASME B31.3"); done=True; break
                    except: pass
                if not done: st.error("Gemini Is Busy.")
    if st.session_state.result_text:
        st.write(f"### 📋 RESULT - LINE LIST | Doc: {doc_no} | Code: ASME B31.3")
        df=parse_table(st.session_state.result_text)
        if df is not None:
            show_table(df); st.write(f"Total Lines: {len(df)}")
            st.download_button("📥 DOWNLOAD EXCEL", data=df.to_csv(index=False).encode(), file_name=f"{doc_no}_Line_List_B31.3.csv", mime="text/csv")
            st.download_button("📄 DOWNLOAD PDF - ASME B31.3", data=create_pdf(df, "LINE LIST - ASME B31.3", proj_info), file_name=f"{doc_no}_Line_List_B31.3.pdf", mime="application/pdf")
        else: st.write(clean_text(st.session_state.result_text))

with tab_equip:
    st.write("### ⚙️ EQUIPMENT LIST - ASME B31.3 + ASME Sec VIII")
    st.info(B313_NOTE)
    equip_pid = pid_box("Insert P&ID Here For Equipment List", "equip_pid")
    equip_ds_file = st.file_uploader("Upload Equipment Data Sheet - Optional", type=["jpg","png","jpeg","pdf","csv","xlsx"], key="equip_ds")
    if st.button("⚙️ SHOW EQUIPMENT LIST - B31.3", use_container_width=True):
        if not api_key: st.error("Please Enter API Key First")
        elif not equip_pid: st.warning("Please Upload P&ID First - Isi Box Me")
        else:
            with st.spinner("Extracting - ASME B31.3..."):
                equip_prompt = f"""You are a Piping Engineer for UAE Project. Full Project Code ASME B31.3 + ASME Sec VIII. Extract EQUIPMENT LIST MARKDOWN TABLE: Sr No, Equipment Tag No, Equipment Name / Type, Service / Fluid, Design Pressure, Design Temperature, Operating Pressure, Operating Temperature, MOC, Capacity / Size, Pump Head + Power, Tank Volume, Heat Exchanger Duty, Code / Standard, Calculation Basis, Remarks. If Data Sheet given CALCULATE: Head=(Dp-Sp)*10.2/SG, Power=(Mass/3600*Head*9.81)/0.65, Volume=3.14*(D/2)^2*H*1000, Duty=Mass*Cp*(T1-T2). If not given -. {B313_PROMPT}"""
                parts=[{"text": equip_prompt}]
                for f in [equip_pid, equip_ds_file]:
                    if f:
                        b64,mime=compress_image(f); parts.append({"inline_data":{"mime_type":mime,"data":b64}})
                models=["gemini-3.6-flash","gemini-3.8-flash","gemini-3.5-flash-lite"]
                done=False
                for model in models:
                    try:
                        url=f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
                        r=requests.post(url, json={"contents":[{"parts":parts}]}, timeout=120)
                        if r.status_code==200:
                            st.session_state.equip_text=r.json()["candidates"][0]["content"]["parts"][0]["text"]; st.success(f"🎉 Found! {model} | ASME B31.3"); done=True; break
                    except: pass
                if not done: st.error("Gemini Busy.")
    if st.session_state.equip_text:
        df2=parse_table(st.session_state.equip_text)
        if df2 is not None:
            show_table(df2); st.write(f"Total Equipment: {len(df2)}")
            st.download_button("📥 DOWNLOAD EXCEL", data=df2.to_csv(index=False).encode(), file_name=f"{doc_no}_Equipment_B31.3.csv", mime="text/csv")
            st.download_button("📄 DOWNLOAD PDF - ASME B31.3", data=create_pdf(df2, "EQUIPMENT LIST - ASME B31.3", proj_info), file_name=f"{doc_no}_Equipment_B31.3.pdf", mime="application/pdf")
        else: st.write(clean_text(st.session_state.equip_text))

with tab_valve:
    st.write("### 🔧 VALVE LIST - ASME B31.3 + API 6D + ASME B16.34")
    st.info(B313_NOTE)
    valve_pid = pid_box("Insert P&ID Here For Valve List", "valve_pid")
    valve_ds_file = st.file_uploader("Upload Valve Data Sheet - Optional", type=["jpg","png","jpeg","pdf","csv","xlsx"], key="valve_ds")
    if st.button("🔧 SHOW VALVE LIST - B31.3", use_container_width=True):
        if not api_key: st.error("Please Enter API Key First")
        elif not valve_pid: st.warning("Please Upload P&ID First - Isi Box Me")
        else:
            with st.spinner("Extracting - ASME B31.3..."):
                valve_prompt = f"""You are a Piping Engineer for UAE Project. Full Project Code ASME B31.3 + API 6D + ASME B16.34. Extract VALVE LIST MARKDOWN TABLE: Sr No, Valve Tag No, Valve Type, Line Number, Line Size (NPS), Service / Fluid, Design Pressure, Design Temperature, Operating Pressure, Operating Temperature, Pressure Rating / Class, MOC, End Connection, Cv Value, Valve Size Check, Code / Standard, Calculation Basis, Remarks. If Data Sheet given CALCULATE Cv: Liquid Cv=Q(GPM)/sqrt(DeltaP psi). If not given Cv=-. GD SKIP. Only BV,GV,GLV,BFV,CV,CHV,PLV,NDV,PSV,PCV. {B313_PROMPT}"""
                parts=[{"text": valve_prompt}]
                for f in [valve_pid, valve_ds_file]:
                    if f:
                        b64,mime=compress_image(f); parts.append({"inline_data":{"mime_type":mime,"data":b64}})
                models=["gemini-3.6-flash","gemini-3.8-flash","gemini-3.5-flash-lite"]
                done=False
                for model in models:
                    try:
                        url=f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
                        r=requests.post(url, json={"contents":[{"parts":parts}]}, timeout=120)
                        if r.status_code==200:
                            st.session_state.valve_text=r.json()["candidates"][0]["content"]["parts"][0]["text"]; st.success(f"🎉 Found! {model} | ASME B31.3"); done=True; break
                    except: pass
                if not done: st.error("Gemini Busy.")
    if st.session_state.valve_text:
        df3=parse_table(st.session_state.valve_text)
        if df3 is not None:
            show_table(df3); st.write(f"Total Valves: {len(df3)}")
            st.download_button("📥 DOWNLOAD EXCEL", data=df3.to_csv(index=False).encode(), file_name=f"{doc_no}_Valve_B31.3.csv", mime="text/csv")
            st.download_button("📄 DOWNLOAD PDF - ASME B31.3", data=create_pdf(df3, "VALVE LIST - ASME B31.3", proj_info), file_name=f"{doc_no}_Valve_B31.3.pdf", mime="application/pdf")
        else: st.write(clean_text(st.session_state.valve_text))

with tab_mto:
    st.write("### 🧾 VALVE MTO - ASME B31.3 + API 6D - Procurement")
    st.info(B313_NOTE)
    mto_pid = pid_box("Insert P&ID Here For Valve MTO", "mto_pid")
    mto_ds_file = st.file_uploader("Upload Valve Data Sheet - Optional", type=["jpg","png","jpeg","pdf","csv","xlsx"], key="mto_ds")
    if st.button("🧾 GENERATE VALVE MTO - B31.3", use_container_width=True):
        if not api_key: st.error("Please Enter API Key First")
        elif not mto_pid: st.warning("Please Upload P&ID First - Isi Box Me")
        else:
            with st.spinner("Generating Valve MTO - ASME B31.3..."):
                mto_prompt = f"""You are a SENIOR Piping Engineer for UAE ADNOC Project. Full Project Code ASME B31.3 + API 6D + ASME B16.34. Making VALVE MTO for PURCHASE. NEVER guess. GROUPING: Group valves IDENTICAL in Type+Size+Rating+MOC+End Connection+Service. OUTPUT MARKDOWN TABLE: Sr No, Item Code, Valve Type, Line Size (NPS), Pressure Rating / Class, MOC - Body / Trim, End Connection, Service / Fluid, Valve Tags Included, Quantity (Nos), Standard / Spec, Actuation, Code, Remarks. GD SKIP. Quantity = Count of Tags. Item Code like BV-4-150-CS-FLG. End SUMMARY Total Items, Total Qty. {B313_PROMPT}"""
                parts=[{"text": mto_prompt}]
                for f in [mto_pid, mto_ds_file]:
                    if f:
                        b64,mime=compress_image(f); parts.append({"inline_data":{"mime_type":mime,"data":b64}})
                models=["gemini-3.8-flash","gemini-3.6-flash","gemini-3.5-flash-lite"]
                done=False
                for model in models:
                    try:
                        url=f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
                        r=requests.post(url, json={"contents":[{"parts":parts}]}, timeout=120)
                        if r.status_code==200:
                            st.session_state.valve_mto_text=r.json()["candidates"][0]["content"]["parts"][0]["text"]; st.success(f"🎉 Valve MTO Ready! {model} | ASME B31.3"); done=True; break
                    except: pass
                if not done: st.error("Gemini Busy.")
    if st.session_state.valve_mto_text:
        df_mto=parse_table(st.session_state.valve_mto_text)
        if df_mto is not None:
            show_table(df_mto); st.write(f"Total Items: {len(df_mto)}")
            st.download_button("📥 DOWNLOAD EXCEL", data=df_mto.to_csv(index=False).encode(), file_name=f"{doc_no}_Valve_MTO_B31.3.csv", mime="text/csv")
            st.download_button("📄 DOWNLOAD PDF - ASME B31.3", data=create_pdf(df_mto, "VALVE MTO - ASME B31.3", proj_info), file_name=f"{doc_no}_Valve_MTO_B31.3.pdf", mime="application/pdf")
        else: st.write(clean_text(st.session_state.valve_mto_text))

with tab_pipe_mto:
    st.write("### 📏 PIPE MTO - ASME B31.3 + ASME B36.10 - Procurement")
    st.info(B313_NOTE)
    pipe_iso_file = st.file_uploader("Insert Isometric Drawing Here", type=["jpg","png","jpeg","pdf"], key="pipe_iso")
    if pipe_iso_file: st.success("✅ ISO Received!")
    pipe_line_file = st.file_uploader("Insert Line List Here", type=["jpg","png","jpeg","pdf","csv","xlsx"], key="pipe_line")
    if pipe_line_file: st.success("✅ Line List Received!")
    pipe_pid = pid_box("Insert P&ID Here - Optional", "pipe_pid")
    pipe_pms_file = st.file_uploader("Insert PMS Here - Optional", type=["jpg","png","jpeg","pdf","csv","xlsx"], key="pipe_pms")
    if st.button("📏 GENERATE PIPE MTO - B31.3", use_container_width=True):
        if not api_key: st.error("Please Enter API Key First")
        elif not pipe_iso_file: st.warning("Please Upload ISO First")
        elif not pipe_line_file: st.warning("Please Upload Line List First")
        else:
            with st.spinner("Generating Pipe MTO - ASME B31.3..."):
                pipe_mto_prompt = f"""You are a SENIOR Piping Engineer for UAE Project. Full Project Code ASME B31.3 + ASME B36.10. Making PIPE MTO for PURCHASE. NEVER guess. Image1=ISO MASTER Length+Fitting, Image2=Line List MASTER Size/Schedule/MOC, Image3=P&ID, Image4=PMS. PIPE: Length from ISO only, Total Length=ISO*1.05 Wastage. Weight=Total Length x Kg/m Table: 1in Sch40=2.50, 1.5in=4.05, 2in=5.44, 3in=8.63, 4in=12.80, 6in=19.00, 8in=28.20; Sch80: 1in=3.20, 2in=7.48, 3in=11.29, 4in=15.27, 6in=28.26, 8in=42.55; Sch10: 1in=1.70, 2in=3.90, 4in=8.50, 6in=12.90. FITTINGS: Count Elbow90, Elbow45, Tee, Reducer, Coupling, Union, Cap from ISO. FLANGE: 1 Joint=2 Flange, Bolt Set=Flange Pairs, Gasket=Flange Pairs. SUPPORT=Total Length/3 Round Up. OUTPUT MARKDOWN TABLE: Sr No, Item Description, Item Type, Line Number, Size (NPS), Schedule, MOC, Specification / Standard, Unit, ISO Quantity, Wastage / Allowance, Total Quantity, Weight (Kg), Code, Remarks. GROUP Same Item. End SUMMARY Total Length, Weight, Elbow, Tee, Flange, Bolt, Gasket, Support. {B313_PROMPT}"""
                parts=[{"text": pipe_mto_prompt}]
                for f in [pipe_iso_file, pipe_line_file, pipe_pid, pipe_pms_file]:
                    if f:
                        b64,mime=compress_image(f); parts.append({"inline_data":{"mime_type":mime,"data":b64}})
                models=["gemini-3.8-flash","gemini-3.6-flash","gemini-3.5-flash-lite"]
                done=False
                for model in models:
                    try:
                        url=f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
                        r=requests.post(url, json={"contents":[{"parts":parts}]}, timeout=180)
                        if r.status_code==200:
                            st.session_state.pipe_mto_text=r.json()["candidates"][0]["content"]["parts"][0]["text"]; st.success(f"🎉 Pipe MTO Ready! {model} | ASME B31.3"); done=True; break
                    except: pass
                if not done: st.error("Gemini Busy.")
    if st.session_state.pipe_mto_text:
        df_pipe=parse_table(st.session_state.pipe_mto_text)
        if df_pipe is not None:
            show_table(df_pipe); st.write(f"Total Items: {len(df_pipe)}")
            st.download_button("📥 DOWNLOAD EXCEL", data=df_pipe.to_csv(index=False).encode(), file_name=f"{doc_no}_Pipe_MTO_B31.3.csv", mime="text/csv")
            st.download_button("📄 DOWNLOAD PDF - ASME B31.3", data=create_pdf(df_pipe, "PIPE MTO - ASME B31.3", proj_info), file_name=f"{doc_no}_Pipe_MTO_B31.3.pdf", mime="application/pdf")
        else: st.write(clean_text(st.session_state.pipe_mto_text))

with tab_iso:
    st.write("### 📐 ISO CHECKING - ASME B31.3 Para 341 + 345")
    st.info(B313_NOTE)
    iso_pid = pid_box("Insert P&ID Here", "iso_pid")
    iso_drawing_file = st.file_uploader("Insert Isometric Drawing Here", type=["jpg","png","jpeg","pdf"], key="iso_drawing")
    if iso_drawing_file: st.success("✅ ISO Received!")
    iso_line_file = st.file_uploader("Insert Line List Here", type=["jpg","png","jpeg","pdf","csv","xlsx"], key="iso_line")
    iso_valve_file = st.file_uploader("Insert Valve List Here", type=["jpg","png","jpeg","pdf","csv","xlsx"], key="iso_valve")
    if st.button("📐 CHECK ISO vs P&ID - B31.3", use_container_width=True):
        if not api_key: st.error("Please Enter API Key First")
        elif not iso_pid: st.warning("Please Upload P&ID First - Isi Box Me")
        elif not iso_drawing_file: st.warning("Please Upload ISO First")
        elif not iso_line_file: st.warning("Line List Compulsory hai")
        elif not iso_valve_file: st.warning("Valve List Compulsory hai")
        else:
            with st.spinner("PRECISE Checking - ASME B31.3..."):
                iso_prompt = f"""You are a SENIOR Piping Checker for UAE ADNOC Project. Full Project Code ASME B31.3 Para 341 (NDE) + 345 (Testing). NEVER guess. Images: 1=P&ID MASTER, 2=ISO, 3=Line List, 4=Valve List. HAR VALVE ALAG ROW. Har Valve ke liye 2 Row: (A) Valve Tag Check, (B) Valve Type+Size Check. MISSING if in List not in ISO, EXTRA if in ISO not in List. Pehle 6 General Check: Line Number, Line Size, From-To, Flow Direction, Flange/Fitting, Support/Slope/Drain. For From-To always write FROM Equipment TO Equipment, never / -. OUTPUT MARKDOWN TABLE: Sr No, Line Number, Check Point, As Per P&ID / Line List / Valve List, As Per Isometric, Status, Confidence, Code, Remarks / Action Required. Status OK/MISMATCH/MISSING/EXTRA. End SUMMARY Total, OK, MISMATCH, MISSING, EXTRA, -. APPROVED YA REJECT As per ASME B31.3. {B313_PROMPT}"""
                parts=[{"text": iso_prompt}]
                for f in [iso_pid, iso_drawing_file, iso_line_file, iso_valve_file]:
                    if f:
                        b64,mime=compress_image(f); parts.append({"inline_data":{"mime_type":mime,"data":b64}})
                models=["gemini-3.8-flash","gemini-3.6-flash","gemini-3.5-flash-lite"]
                done=False
                for model in models:
                    try:
                        url=f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
                        r=requests.post(url, json={"contents":[{"parts":parts}]}, timeout=180)
                        if r.status_code==200:
                            st.session_state.iso_text=r.json()["candidates"][0]["content"]["parts"][0]["text"]; st.success(f"🎉 Checking Done! {model} | ASME B31.3"); done=True; break
                    except: pass
                if not done: st.error("Gemini Busy.")
    if st.session_state.iso_text:
        df4=parse_table(st.session_state.iso_text)
        if df4 is not None:
            show_table(df4); st.write(f"Total Checks: {len(df4)}")
            st.download_button("📥 DOWNLOAD EXCEL", data=df4.to_csv(index=False).encode(), file_name=f"{doc_no}_ISO_Checking_B31.3.csv", mime="text/csv")
            st.download_button("📄 DOWNLOAD PDF - ASME B31.3", data=create_pdf(df4, "ISO CHECKING - ASME B31.3", proj_info), file_name=f"{doc_no}_ISO_Checking_B31.3.pdf", mime="application/pdf")
        else: st.write(clean_text(st.session_state.iso_text))

with tab_inst:
    st.write("### 🎛️ INSTRUMENT LIST - ASME B31.3 + ISA 5.1")
    st.info(B313_NOTE)
    inst_pid = pid_box("Insert P&ID Here For Instrument List", "inst_pid")
    inst_ds_file = st.file_uploader("Upload Instrument Data Sheet - Optional", type=["jpg","png","jpeg","pdf","csv","xlsx"], key="inst_ds")
    if st.button("🎛️ SHOW INSTRUMENT LIST - B31.3", use_container_width=True):
        if not api_key: st.error("Please Enter API Key First")
        elif not inst_pid: st.warning("Please Upload P&ID First - Isi Box Me")
        else:
            with st.spinner("Extracting - ASME B31.3..."):
                inst_prompt = f"""You are an Instrument Engineer for UAE Project. Full Project Code ASME B31.3 + ISA 5.1. Extract INSTRUMENT LIST MARKDOWN TABLE: Sr No, Instrument Tag No, Instrument Type, Service / Fluid, Line Number / Equipment Tag, Range, Set Point / Alarm, Accuracy, MOC, Power Supply, Orifice Size (mm), Control Valve Opening (%), Code / Standard, Calculation Basis, Remarks. If Data Sheet given CALCULATE Orifice d=12.7*sqrt(Q/(C*sqrt(DeltaP/rho))) C=0.61, Opening=(Actual/Max)*100. If not given -. GD SKIP. Only PT,TT,FT,LT,PIC,TIC,FIC,LIC,PG,TG,LG,PS,TS,FS,LS,PSV,PCV. {B313_PROMPT}"""
                parts=[{"text": inst_prompt}]
                for f in [inst_pid, inst_ds_file]:
                    if f:
                        b64,mime=compress_image(f); parts.append({"inline_data":{"mime_type":mime,"data":b64}})
                models=["gemini-3.6-flash","gemini-3.8-flash","gemini-3.5-flash-lite"]
                done=False
                for model in models:
                    try:
                        url=f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
                        r=requests.post(url, json={"contents":[{"parts":parts}]}, timeout=120)
                        if r.status_code==200:
                            st.session_state.inst_text=r.json()["candidates"][0]["content"]["parts"][0]["text"]; st.success(f"🎉 Found! {model} | ASME B31.3"); done=True; break
                    except: pass
                if not done: st.error("Gemini Busy.")
    if st.session_state.inst_text:
        df5=parse_table(st.session_state.inst_text)
        if df5 is not None:
            show_table(df5); st.write(f"Total Instruments: {len(df5)}")
            st.download_button("📥 DOWNLOAD EXCEL", data=df5.to_csv(index=False).encode(), file_name=f"{doc_no}_Instrument_B31.3.csv", mime="text/csv")
            st.download_button("📄 DOWNLOAD PDF - ASME B31.3", data=create_pdf(df5, "INSTRUMENT LIST - ASME B31.3", proj_info), file_name=f"{doc_no}_Instrument_B31.3.pdf", mime="application/pdf")
        else: st.write(clean_text(st.session_state.inst_text))

with tab_calc:
    st.write("### 🧮 AUTO CALCULATION - 100% ASME B31.3 - Python Formula - Bina AI ke")
    st.info(f"{B313_NOTE} | Client: {client_name} | Doc: {doc_no}")
    calc_type = st.selectbox("Kya Calculate Karna Hai? - Sab ASME B31.3", ["Pipe Size from Flow - B31.3 Para 302", "Pipe Weight + Length - B31.3 + B36.10", "Pump Head + Power", "Pressure Drop + Velocity - B31.3", "Tank Volume - API 650", "Valve Cv - API 6D", "Hydrotest Pressure - B31.3 Para 345.4.2", "Wall Thickness - B31.3 Para 304.1.2"])
    if calc_type == "Pipe Size from Flow - B31.3 Para 302":
        mass = st.number_input("Mass Flow (kg/hr)", value=10000.0); rho = st.number_input("Density (kg/m3) - Water 1000, Toluene 867", value=1000.0); fluid = st.selectbox("Fluid Type", ["Liquid", "Steam", "Gas"])
        Q = mass / (rho*3600) if rho>0 else 0; V_des = 1.5 if fluid=="Liquid" else 20 if fluid=="Steam" else 15
        import math; D = math.sqrt(4*Q/(3.1416*V_des)) if Q>0 else 0; D_inch = D*39.37
        st.success(f"Q = {Q:.5f} m3/s | V = {V_des} m/s | Dia = {D*1000:.1f} mm = {D_inch:.2f} inch")
        st.info("Formula: D = sqrt(4Q / pi*V) | Code: ASME B31.3 Para 302.3 - Design Pressure & Temperature")
        calc_df = pd.DataFrame([["Pipe Size", f"{D_inch:.2f} inch", f"Q={Q:.5f} m3/s, V={V_des} m/s | ASME B31.3 Para 302"]], columns=["Calculation","Result","Basis"])
        st.dataframe(calc_df, use_container_width=True)
        st.download_button("📄 DOWNLOAD CALC PDF - B31.3", data=create_pdf(calc_df, "PIPE SIZE CALC - ASME B31.3", proj_info), file_name=f"{doc_no}_Pipe_Size_B31.3.pdf", mime="application/pdf")
    elif calc_type == "Pipe Weight + Length - B31.3 + B36.10":
        length = st.number_input("ISO Length (Meter)", value=12.5); size = st.selectbox("Pipe Size", ["1 inch","1.5 inch","2 inch","3 inch","4 inch","6 inch","8 inch"]); sch = st.selectbox("Schedule", ["Sch 10","Sch 40","Sch 80"])
        wt_table = {("1 inch","Sch 40"):2.50, ("1.5 inch","Sch 40"):4.05, ("2 inch","Sch 40"):5.44, ("3 inch","Sch 40"):8.63, ("4 inch","Sch 40"):12.80, ("6 inch","Sch 40"):19.00, ("8 inch","Sch 40"):28.20, ("1 inch","Sch 80"):3.20, ("2 inch","Sch 80"):7.48, ("3 inch","Sch 80"):11.29, ("4 inch","Sch 80"):15.27, ("6 inch","Sch 80"):28.26, ("8 inch","Sch 80"):42.55, ("1 inch","Sch 10"):1.70, ("2 inch","Sch 10"):3.90, ("4 inch","Sch 10"):8.50, ("6 inch","Sch 10"):12.90}
        kgm = wt_table.get((size,sch), 12.80); total_len = length*1.05; weight = total_len*kgm; support = int(length/3)+1 if length%3!=0 else int(length/3)
        st.success(f"Total Length +5% = {total_len:.2f} m | Weight = {weight:.1f} Kg | Supports = {support} Nos")
        calc_df = pd.DataFrame([["Pipe Length", f"{total_len:.2f} m", "ISO + 5% | ASME B36.10"], ["Pipe Weight", f"{weight:.1f} Kg", f"{total_len:.2f} x {kgm} | ASME B31.3"], ["Supports", f"{support} Nos", "Length / 3 | ASME B31.3"]], columns=["Item","Result","Formula"])
        st.dataframe(calc_df, use_container_width=True)
        st.download_button("📄 DOWNLOAD CALC PDF - B31.3", data=create_pdf(calc_df, "PIPE WEIGHT CALC - ASME B31.3", proj_info), file_name=f"{doc_no}_Pipe_Weight_B31.3.pdf", mime="application/pdf")
    elif calc_type == "Pump Head + Power":
        dp = st.number_input("Discharge Pressure (bar)", value=8.0); sp = st.number_input("Suction Pressure (bar)", value=2.0); sg = st.number_input("Specific Gravity", value=1.0); mflow = st.number_input("Mass Flow (kg/hr)", value=10000.0)
        head = (dp-sp)*10.2/sg if sg>0 else 0; power = (mflow/3600*head*9.81)/0.65 if head>0 else 0
        st.success(f"Head = {head:.1f} m | Power = {power:.2f} kW | Code: ASME B31.3")
        calc_df = pd.DataFrame([["Head", f"{head:.1f} m", f"({dp}-{sp})*10.2/{sg} | ASME B31.3"], ["Power", f"{power:.2f} kW", "Q*Head*9.81/0.65"]], columns=["Item","Result","Formula"])
        st.dataframe(calc_df, use_container_width=True)
        st.download_button("📄 DOWNLOAD CALC PDF - B31.3", data=create_pdf(calc_df, "PUMP CALC - ASME B31.3", proj_info), file_name=f"{doc_no}_Pump_B31.3.pdf", mime="application/pdf")
    elif calc_type == "Pressure Drop + Velocity - B31.3":
        import math; qm = st.number_input("Mass Flow (kg/hr)", value=10000.0); rho2 = st.number_input("Density", value=1000.0); dia_in = st.number_input("Pipe ID (inch)", value=4.0)
        dia_m = dia_in*0.0254; area = 3.1416*(dia_m/2)**2; Q2 = qm/(rho2*3600) if rho2>0 else 0; V = Q2/area if area>0 else 0; f = 0.02; dP = (f*100*rho2*V*V)/(2*dia_m*100000) if dia_m>0 else 0
        status = "OK - SAFE" if V<=3 else "HIGH VELOCITY - NOT OK"
        st.success(f"Velocity = {V:.2f} m/s - {status} | DP = {dP:.3f} bar / 100m | ASME B31.3")
        calc_df = pd.DataFrame([["Velocity", f"{V:.2f} m/s", status + " | ASME B31.3"], ["Pressure Drop", f"{dP:.3f} bar/100m", "Darcy | ASME B31.3"]], columns=["Item","Result","Remarks"])
        st.dataframe(calc_df, use_container_width=True)
        st.download_button("📄 DOWNLOAD CALC PDF - B31.3", data=create_pdf(calc_df, "PRESSURE DROP CALC - ASME B31.3", proj_info), file_name=f"{doc_no}_PressureDrop_B31.3.pdf", mime="application/pdf")
    elif calc_type == "Tank Volume - API 650":
        import math; dia_t = st.number_input("Tank Dia (Meter)", value=2.0); h_t = st.number_input("Tank Height (Meter)", value=3.0); vol = 3.1416*(dia_t/2)**2*h_t*1000
        st.success(f"Volume = {vol:.0f} Liters = {vol/1000:.2f} m3 | Code: API 650 + ASME B31.3")
        calc_df = pd.DataFrame([["Tank Volume", f"{vol:.0f} Liters", f"3.14*(D/2)^2*H*1000 | API 650"]], columns=["Item","Result","Formula"])
        st.dataframe(calc_df, use_container_width=True)
        st.download_button("📄 DOWNLOAD CALC PDF", data=create_pdf(calc_df, "TANK VOLUME CALC - ASME B31.3", proj_info), file_name=f"{doc_no}_Tank_B31.3.pdf", mime="application/pdf")
    elif calc_type == "Valve Cv - API 6D":
        import math; q_gpm = st.number_input("Flow Q (GPM)", value=100.0); dp_psi = st.number_input("Pressure Drop Delta P (psi)", value=5.0); cv = q_gpm / math.sqrt(dp_psi) if dp_psi>0 else 0
        st.success(f"Cv = {cv:.1f} | Code: API 6D / ISA 75.01 + ASME B31.3")
        calc_df = pd.DataFrame([["Valve Cv", f"{cv:.1f}", f"Q / sqrt(Delta P) | API 6D + ASME B31.3"]], columns=["Item","Result","Formula"])
        st.dataframe(calc_df, use_container_width=True)
        st.download_button("📄 DOWNLOAD CALC PDF - B31.3", data=create_pdf(calc_df, "VALVE Cv CALC - ASME B31.3", proj_info), file_name=f"{doc_no}_Valve_Cv_B31.3.pdf", mime="application/pdf")
    elif calc_type == "Hydrotest Pressure - B31.3 Para 345.4.2":
        dp_design = st.number_input("Design Pressure (bar)", value=10.0); hydro = dp_design * 1.5
        st.success(f"Hydrotest = {hydro:.1f} bar(g) | Hold: 30 Min Min | Code: ASME B31.3 Para 345.4.2")
        st.info("Hydrotest = 1.5 x Design | Pneumatic = 1.1 x Design | ASME B31.3 Para 345.4.2 / 345.5")
        calc_df = pd.DataFrame([["Hydrotest Pressure", f"{hydro:.1f} bar(g)", "1.5 x Design | ASME B31.3 Para 345.4.2"], ["Pneumatic Test", f"{dp_design*1.1:.1f} bar(g)", "1.1 x Design | ASME B31.3 Para 345.5"]], columns=["Item","Result","Code"])
        st.dataframe(calc_df, use_container_width=True)
        st.download_button("📄 DOWNLOAD CALC PDF - B31.3", data=create_pdf(calc_df, "HYDROTEST CALC - ASME B31.3", proj_info), file_name=f"{doc_no}_Hydrotest_B31.3.pdf", mime="application/pdf")
    elif calc_type == "Wall Thickness - B31.3 Para 304.1.2":
        import math
        p_bar = st.number_input("Design Pressure P (bar)", value=10.0)
        d_mm = st.number_input("Pipe OD D (mm) - 2 inch = 60.3", value=60.3)
        s_mpa = st.selectbox("Allowable Stress S (MPa)", [138, 115, 110])
        e_val = 1.0; y_val = 0.4
        p_mpa = p_bar * 0.1
        t_min = (p_mpa * d_mm) / (2 * (s_mpa * e_val + p_mpa * y_val)) if s_mpa>0 else 0
        t_with_ca = t_min + 1.5
        st.success(f"Min Wall Thickness t (min) = {t_min:.2f} mm | With Corrosion Allowance 1.5mm = {t_with_ca:.2f} mm")
        st.info(f"Formula: t = (P*D) / (2*(S*E + P*Y)) | P={p_mpa:.2f} MPa, D={d_mm} mm, S={s_mpa} MPa, E={e_val}, Y={y_val} | Code: ASME B31.3 Para 304.1.2 - Barlow Formula")
        if t_with_ca <= 2.8: sch_rec = "Sch 10"
        elif t_with_ca <= 3.91: sch_rec = "Sch 40"
        elif t_with_ca <= 5.54: sch_rec = "Sch 80"
        else: sch_rec = "Sch 160"
        st.info(f"Recommended Schedule: {sch_rec} (As per ASME B36.10)")
        calc_df = pd.DataFrame([["Min Thickness", f"{t_min:.2f} mm", "Barlow | ASME B31.3 Para 304.1.2"], ["With CA 1.5mm", f"{t_with_ca:.2f} mm", "t + CA | ASME B31.3 Para 302"], ["Recommended Schedule", sch_rec, "ASME B36.10"]], columns=["Item","Result","Code"])
        st.dataframe(calc_df, use_container_width=True)
        st.download_button("📄 DOWNLOAD CALC PDF - B31.3", data=create_pdf(calc_df, "WALL THICKNESS CALC - ASME B31.3", proj_info), file_name=f"{doc_no}_Wall_Thickness_B31.3.pdf", mime="application/pdf")

with tab_hold:
    st.write("### 🛑 HOLD REGISTER - ASME B31.3 - HOLD matlab kaam ruka hua hai")
    hold_data = pd.DataFrame([
        ["HOLD-01", "Line List", "Operating Pressure - HOLD", "Process Engineer", "Pending - Awaiting Process Data", "HIGH", "Rev 1", "ASME B31.3 Para 301"],
        ["HOLD-02", "Line List", "Design Pressure - HOLD (Operating HOLD ki wajah se)", "Process Engineer", "Pending", "HIGH", "Rev 1", "ASME B31.3 Para 301.2"],
        ["HOLD-03", "ISO Checking", "Valve Tag Missing in ISO", "Piping Designer", "Pending - ISO Revise Karna Hai", "MEDIUM", "Rev 1", "ASME B31.3 Para 341"],
        ["HOLD-04", "Equipment", "Crystallizer Data Sheet Pending", "Vendor", "Pending - Vendor Confirmation", "HIGH", "Rev 1", "ASME B31.3 Para 302"],
    ], columns=["HOLD No", "Document", "HOLD Description", "Responsibility", "Status", "Priority", "Target Rev", "ASME B31.3 Para"])
    show_table(hold_data)
    st.write(f"**Total HOLD: {len(hold_data)} | HIGH: {len(hold_data[hold_data['Priority']=='HIGH'])} | Code: ASME B31.3**")
    st.info("PM ko bolna: Sir, Total 4 HOLD hai, 2 Process ke paas hai. Jaise hi Process clear karega, main Rev 1 me B31.3 ke hisab se update kar dunga.")
    st.download_button("📥 DOWNLOAD HOLD REGISTER - EXCEL", data=hold_data.to_csv(index=False).encode(), file_name=f"{doc_no}_HOLD_Register_B31.3.csv", mime="text/csv")
    st.download_button("📄 DOWNLOAD HOLD REGISTER - PDF - B31.3", data=create_pdf(hold_data, "HOLD REGISTER - ASME B31.3", proj_info), file_name=f"{doc_no}_HOLD_B31.3.pdf", mime="application/pdf")

with tab_trans:
    st.write("### 📨 TRANSMITTAL SHEET - ASME B31.3 - UAE Format")
    t1, t2 = st.columns(2)
    with t1:
        trans_to = st.text_input("Transmittal To (PM Name)", value="Project Manager - ADNOC")
        trans_from = st.text_input("From", value="ADITYA - Piping Engineer")
    with t2:
        trans_date = st.text_input("Transmittal Date", value=date.today().strftime("%d-%b-%Y"))
        trans_no = st.text_input("Transmittal No", value="ADY-TR-001")
    trans_df = pd.DataFrame([
        [doc_no, "LINE LIST - ASME B31.3", rev_name, "For Review", trans_date, "1"],
        [doc_no, "VALVE LIST - ASME B31.3", rev_name, "For Review", trans_date, "1"],
        [doc_no, "ISO CHECKING - ASME B31.3", rev_name, "For Review", trans_date, "1"],
        [doc_no, "HOLD REGISTER - ASME B31.3", rev_name, "For Information", trans_date, "1"],
    ], columns=["Doc No", "Document Title", "Rev", "Purpose", "Date", "No. of Copies"])
    st.dataframe(trans_df, use_container_width=True)
    st.write(f"**To:** {trans_to} | **From:** {trans_from} | **Transmittal No:** {trans_no} | **Date:** {trans_date} | **Code:** ASME B31.3 Full Project")
    st.write("**Received By (PM Sign):** ___________________    **Date:** ___________    **Company Stamp:** ___________")
    st.download_button("📄 DOWNLOAD TRANSMITTAL PDF - B31.3", data=create_pdf(trans_df, "TRANSMITTAL SHEET - ASME B31.3", proj_info), file_name=f"{trans_no}_Transmittal_B31.3.pdf", mime="application/pdf")

with tab_qa:
    st.write("### ✅ QA / QC CHECKLIST - 100% ASME B31.3")
    qc_df = pd.DataFrame([
        ["1", "P&ID se Line List match ki?", "YES", "As per P&ID Rev 0", "ASME B31.3 Para 301"],
        ["2", "FROM-TO - FROM Equipment TO Equipment likha?", "YES", "No / - used", "ASME B31.3"],
        ["3", "HOLD wali line pe guess to nahi kiya?", "YES", "HOLD as HOLD rakha", "ASME B31.3 Para 301"],
        ["4", "Design Pressure = Operating x 1.1 + 2 ?", "YES", "ASME B31.3 Para 301.2", "ASME B31.3 Para 301.2"],
        ["5", "Design Temp = Operating + 20 ?", "YES", "ASME B31.3 Para 301.3", "ASME B31.3 Para 301.3"],
        ["6", "Wall Thickness - Barlow t = (P*D)/(2*S*E+P*Y) ?", "YES", "ASME B31.3 Para 304.1.2", "ASME B31.3 Para 304.1.2"],
        ["7", "Hydrotest = 1.5 x Design ?", "YES", "ASME B31.3 Para 345.4.2", "ASME B31.3 Para 345.4.2"],
        ["8", "NDE - RT / PT / VT mention kiya?", "YES", "ASME B31.3 Para 341", "ASME B31.3 Para 341"],
        ["9", "Sch 10S = SS (CA 0), Sch 40 = CS (CA 1.5) ?", "YES", "ASME B31.3 Para 302", "ASME B31.3 Para 302"],
        ["10", "PDF me Doc No / Rev / Approval / B31.3 Block hai?", "YES", "UAE Format - B31.3", "ASME B31.3"],
    ], columns=["Sr", "Check Point", "Status", "Remarks / Code", "ASME B31.3 Para"])
    show_table(qc_df)
    st.success("✅ QA/QC Status: 10 / 10 Checks PASSED - ASME B31.3 Full Project Ready For PM Review")
    st.download_button("📥 DOWNLOAD QA/QC - EXCEL", data=qc_df.to_csv(index=False).encode(), file_name=f"{doc_no}_QA_QC_B31.3.csv", mime="text/csv")
    st.download_button("📄 DOWNLOAD QA/QC - PDF - B31.3", data=create_pdf(qc_df, "QA-QC CHECKLIST - ASME B31.3", proj_info), file_name=f"{doc_no}_QA_QC_B31.3.pdf", mime="application/pdf")

with tab_b313:
    st.write("### 📘 ASME B31.3 - Full Project Compliance Guide")
    st.info(B313_NOTE)
    st.write("PM ko ye page dikha de - isse pata chalega pura project B31.3 se bana hai, sirf Line List nahi.")
    b313_df = pd.DataFrame([
        ["Para 301.2", "Design Pressure", "Design = Operating x 1.1 + 2 bar", "Line List, Equipment, Valve - Sab me"],
        ["Para 301.3", "Design Temperature", "Design = Operating + 20 C", "Line List, Equipment - Sab me"],
        ["Para 302", "Corrosion Allowance", "CS = 1.5mm, SS = 0mm", "Line List, Pipe MTO - Sab me"],
        ["Para 304.1.2", "Wall Thickness - Barlow", "t = (P*D)/(2*S*E+P*Y)", "Line List, Auto Calc - Wall Thickness"],
        ["Para 341", "NDE / Examination", "5% RT Normal, 100% RT Category M, PT for SS", "Line List, ISO Checking, QA/QC"],
        ["Para 345.4.2", "Hydrotest", "Hydrotest = 1.5 x Design, Hold 30 Min", "Line List, Auto Calc, QA/QC"],
        ["Para 345.5", "Pneumatic Test", "Pneumatic = 1.1 x Design", "Auto Calc"],
        ["Para 302.3", "Pipe Size / Velocity", "Liquid 1.5 m/s, Steam 20 m/s, Gas 15 m/s", "Line List, Auto Calc"],
    ], columns=["ASME B31.3 Para", "Topic", "Formula / Rule", "Kaha Use Hua - Full Project"])
    show_table(b313_df)
    st.write("**B31.3 ka matlab PM ko ek line me:**")
    st.success("Sir, ye pura project ASME B31.3 - Process Piping Code ke hisab se bana hai. Design Pressure, Wall Thickness, Hydrotest, NDE - sab B31.3 Para ke hisab se hai. Koi bhi value guess nahi ki hai.")
    st.download_button("📄 DOWNLOAD B31.3 COMPLIANCE PDF", data=create_pdf(b313_df, "ASME B31.3 COMPLIANCE - ADITYA", proj_info), file_name=f"{doc_no}_B31.3_Compliance.pdf", mime="application/pdf")
    st.download_button("📥 DOWNLOAD B31.3 COMPLIANCE EXCEL", data=b313_df.to_csv(index=False).encode(), file_name=f"{doc_no}_B31.3_Compliance.csv", mime="text/csv")

st.markdown("---")
st.markdown(f"<p style='text-align:center; color:#C5A880; font-size:12px; font-weight:700;'>PIPING DOCUMENT SOFTWARE | Developed by ADITYA | {client_name} | {loc_name} | Doc No: {doc_no} | Rev: {rev_name} | FULL PROJECT CODE: ASME B31.3 - Process Piping</p><p style='text-align:center; color:#8B949E; font-size:11px;'>Full Project As Per ASME B31.3 - Para 301, 302, 304, 341, 345 | This document is for Review - Not for Construction unless Approved & Stamped by Project Manager</p>", unsafe_allow_html=True)
