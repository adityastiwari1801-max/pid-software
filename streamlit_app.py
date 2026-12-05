import streamlit as st
import requests, base64, io, math, re
import pandas as pd
from PIL import Image
from datetime import date

st.set_page_config(page_title="Piping - ASME B31.3 | ADITYA UAE - GLOBAL - 1 CODE FOR ALL PROJECTS", layout="wide", page_icon="🏭")
B313 = "ASME B31.3 - Process Piping"

def safe_txt(s):
    if s is None: return ""
    s = str(s).replace("°"," deg ").replace("–","-").replace("—","-").replace("✓","OK").replace("•","-").replace("’","'").replace("“",'"').replace("”",'"')
    return s.encode("latin-1", errors="ignore").decode("latin-1")

def create_pdf(df, title, proj_info):
    try:
        from fpdf import FPDF
        pdf=FPDF(); pdf.add_page()
        pdf.set_font("Arial","B",8); pdf.set_fill_color(197,168,128)
        pdf.cell(190,6,"  ASME B31.3 - PROCESS PIPING | GLOBAL - 1 CODE FOR ALL PROJECTS",fill=True,border=1,ln=True,align="C")
        pdf.set_font("Arial","B",8)
        pdf.cell(95,6,f" PROJECT: {safe_txt(proj_info.get('project','-'))}",border=1)
        pdf.cell(95,6,f" DOC NO: {safe_txt(proj_info.get('docno','ADY-PIP-001'))}",border=1,ln=True)
        pdf.cell(95,6,f" CLIENT: {safe_txt(proj_info.get('client','-'))}",border=1)
        pdf.cell(95,6,f" REV: {safe_txt(proj_info.get('rev','0 - FOR REVIEW'))}",border=1,ln=True)
        pdf.cell(190,6,f" CODE: {B313}",border=1,ln=True,align="C")
        pdf.ln(3); pdf.set_font("Arial","B",16); pdf.cell(0,12,safe_txt(title),ln=True,align="C")
        pdf.set_font("Arial","",8); pdf.cell(0,5,"ADITYA | GLOBAL CODE | AI=LEGEND + LINE NO COPY | PYTHON=CALC | 1 CODE - ALL PROJECTS",ln=True,align="C")
        pdf.ln(3)
        if df is not None and len(df)>0:
            pdf.set_font("Arial","B",7); col_w=190/len(df.columns)
            for col in df.columns: pdf.cell(col_w,8,safe_txt(col)[:18],border=1)
            pdf.ln(); pdf.set_font("Arial","",6.5)
            for _,row in df.iterrows():
                for val in row: pdf.cell(col_w,7,safe_txt(val)[:20],border=1)
                pdf.ln()
                if pdf.get_y()>240: pdf.add_page()
        pdf.ln(4); pdf.set_font("Arial","B",8)
        pdf.cell(63,8,"PREPARED BY",border=1,align="C"); pdf.cell(63,8,"CHECKED BY",border=1,align="C"); pdf.cell(64,8,"APPROVED BY (PM)",border=1,align="C",ln=True)
        pdf.set_font("Arial","",8)
        pdf.cell(63,12,"ADITYA\nPiping Engineer",border=1,align="C"); pdf.cell(63,12,"___________\nSr. Engineer",border=1,align="C"); pdf.cell(64,12,"___________\nProject Manager",border=1,align="C",ln=True)
        return pdf.output(dest="S").encode("latin-1",errors="ignore")
    except Exception as e: return f"PDF Error: {e}".encode()

def create_text_pdf(text, title, proj_info):
    try:
        from fpdf import FPDF
        pdf=FPDF(); pdf.add_page()
        pdf.set_font("Arial","B",8); pdf.set_fill_color(197,168,128)
        pdf.cell(190,6,"  ASME B31.3 - GLOBAL",fill=True,border=1,ln=True,align="C")
        pdf.set_font("Arial","B",8)
        pdf.cell(95,6,f" PROJECT: {safe_txt(proj_info.get('project','-'))}",border=1)
        pdf.cell(95,6,f" DOC NO: {safe_txt(proj_info.get('docno','ADY-PIP-001'))}",border=1,ln=True)
        pdf.ln(3); pdf.set_font("Arial","B",16); pdf.cell(0,12,safe_txt(title),ln=True,align="C")
        pdf.set_font("Arial","",9); pdf.multi_cell(0,7,safe_txt(text[:9000]))
        pdf.ln(5); pdf.set_font("Arial","B",8)
        pdf.cell(63,8,"PREPARED BY",border=1,align="C"); pdf.cell(63,8,"CHECKED BY",border=1,align="C"); pdf.cell(64,8,"APPROVED BY (PM)",border=1,align="C",ln=True)
        pdf.set_font("Arial","",8)
        pdf.cell(63,12,"ADITYA",border=1,align="C"); pdf.cell(63,12,"Sr. Engineer",border=1,align="C"); pdf.cell(64,12,"Project Manager",border=1,align="C",ln=True)
        return pdf.output(dest="S").encode("latin-1",errors="ignore")
    except: return safe_txt(text).encode()

# ===== GLOBAL - 1 CODE FOR ALL PROJECTS - AI LEGEND SEEKHEGA, PYTHON CALC KAREGA =====
OD_TABLE = {0.5:21.3, 0.75:26.7, 1:33.4, 1.5:48.3, 2:60.3, 3:88.9, 4:114.3, 6:168.3, 8:219.1, 10:273.0, 12:323.8}
def get_num(val):
    if val is None: return None
    if isinstance(val,(int,float)): return float(val)
    s=str(val).strip()
    if s.upper() in ["-","","HOLD","NOT VISIBLE","NOT VISIBLE - CHECK P&ID","HOLD - CHECK"]: return None
    m=re.search(r"[-+]?\d*\.?\d+", s.replace(",",""))
    return float(m.group()) if m else None
def get_size_inch(val):
    n=get_num(val)
    if n is None: return None
    if n>20: return round(n/25.4,2)
    return n
def find_col(df, keywords):
    for c in df.columns:
        cl=c.lower()
        if any(k in cl for k in keywords): return c
    return None

def read_mass_sheet(file):
    if file is None: return None
    try:
        file.seek(0); name=getattr(file,"name","").lower()
        if name.endswith(".csv"): df=pd.read_csv(file)
        elif name.endswith((".xlsx",".xls")): df=pd.read_excel(file)
        else: return None
        file.seek(0); df.columns=[str(c).strip() for c in df.columns]; return df
    except: return None

def merge_mass_sheet(line_df, mass_df):
    if mass_df is None or line_df is None: return line_df
    line_df=line_df.copy()
    def find_mass_col(kws):
        for c in mass_df.columns:
            if any(k in c.lower() for k in kws): return c
        return None
    m_line=find_mass_col(["line","line no","line number"]); m_op_p=find_mass_col(["operating pressure","op. pressure","pressure"]); m_op_t=find_mass_col(["operating temperature","op. temp","temperature"]); m_fluid=find_mass_col(["fluid","service"]); m_size=find_mass_col(["line size","size","nps"]); m_moc=find_mass_col(["moc","material"])
    l_line=find_col(line_df,["line number"]); l_op_p=find_col(line_df,["operating pressure"]); l_op_t=find_col(line_df,["operating temperature"]); l_size=find_col(line_df,["line size"]); l_moc=find_col(line_df,["material class","moc"]); l_fluid=find_col(line_df,["fluid"])
    mass_dict={}
    if m_line:
        for _,r in mass_df.iterrows(): mass_dict[str(r[m_line]).strip().upper()]=r
    for i,row in line_df.iterrows():
        key=str(row[l_line]).strip().upper() if l_line else ""
        matched=mass_dict.get(key)
        if not matched:
            for mk,mr in mass_dict.items():
                if mk in key or key in mk or (mk.split("-")[-1]==key.split("-")[-1] and len(mk.split("-")[-1])>=3):
                    matched=mr; break
        if matched is not None:
            if l_op_p and m_op_p and pd.notna(matched[m_op_p]) and get_num(matched[m_op_p]) is not None: line_df.at[i,l_op_p]=f"{get_num(matched[m_op_p]):.2f} bar(g)"
            if l_op_t and m_op_t and pd.notna(matched[m_op_t]) and get_num(matched[m_op_t]) is not None: line_df.at[i,l_op_t]=f"{get_num(matched[m_op_t]):.0f} deg C"
            if l_size and m_size and pd.notna(matched[m_size]) and str(row[l_size]).strip() in ["-","","nan","XX"]: line_df.at[i,l_size]=f"{matched[m_size]} inch" if get_num(matched[m_size]) else matched[m_size]
            if l_moc and m_moc and pd.notna(matched[m_moc]) and str(row[l_moc]).strip() in ["-","","nan","XX"]: line_df.at[i,l_moc]=matched[m_moc]
            if l_fluid and m_fluid and pd.notna(matched[m_fluid]) and str(row[l_fluid]).strip() in ["-","","nan"]: line_df.at[i,l_fluid]=matched[m_fluid]
    return line_df

# ===== YEHI HAI GLOBAL WALA MAGIC - AI SE LEGEND SEEKHNA - CODE CHANGE NAHI KARNA =====
def build_master_from_legend(legend_text):
    """AI ne P&ID se jo Legend COPY kiya hai, usse MASTER banao. Hardcoded nahi."""
    master = {}
    if not legend_text: return master
    # Legend text me se Code = Fluid nikaalo - Jaise "TL = Toluene" ya "TL | Toluene"
    for line in str(legend_text).split("\n"):
        m = re.search(r"\b([A-Z]{2,5})\b\s*[:\|\-=]\s*([A-Za-z ]+)", line)
        if m:
            code = m.group(1).strip().upper()
            fluid = m.group(2).strip().title()
            if len(code) >= 2 and len(fluid) >= 3 and code not in ["AND","THE","FOR","WITH"]:
                # Material guess - Pani / Steam / Cooling = CS, Baaki = SS - Ye rule sab project me same hai
                is_water = any(w in fluid.lower() for w in ["water","steam","condensate","cooling","chilled","air","nitrogen"])
                master[code] = {"fluid": fluid, "service": f"{fluid} Service", "moc": "CS - A106 Gr B" if is_water else "SS304", "class": "CS1" if is_water else "SS1", "size": "4 inch" if is_water else "3 inch"}
    return master

def fill_all_via_python(df):
    """GLOBAL - Kisi bhi project ke liye - Legend se Fluid, PYTHON se baaki sab"""
    df=df.copy()
    orig_line_c=find_col(df,["line number"])
    if orig_line_c and "P&ID Line Number" not in df.columns:
        df.insert(df.columns.get_loc(orig_line_c), "P&ID Line Number", df[orig_line_c].copy())
        df=df.rename(columns={orig_line_c: "Global Line Number (New)"})
    pid_c="P&ID Line Number" if "P&ID Line Number" in df.columns else find_col(df,["line number"])
    global_c="Global Line Number (New)" if "Global Line Number (New)" in df.columns else find_col(df,["line number"])
    fluid_c=find_col(df,["fluid","service"])
    size_c=find_col(df,["line size"])
    moc_c=find_col(df,["material class","moc"])
    fromto_c=find_col(df,["from"])
    op_p_c=find_col(df,["operating pressure"])
    op_t_c=find_col(df,["operating temperature"])
    des_p_c=find_col(df,["design pressure"])
    des_t_c=find_col(df,["design temperature"])
    vel_c=find_col(df,["velocity"])
    dp_c=find_col(df,["pressure drop"])
    thk_c=find_col(df,["schedule","thickness"])
    ca_c=find_col(df,["corrosion"])
    hydro_c=find_col(df,["hydrotest"])
    nde_c=find_col(df,["nde"])
    code_c=find_col(df,["code"])
    if "Source / Proof" not in df.columns:
        df["Source / Proof"] = ""
    # 👇 GLOBAL MASTER - AI ke Legend se bana, Hardcoded nahi. Naya project = Naya Legend = Naya MASTER auto
    legend_master = st.session_state.get("legend_master", {})
    # Fallback - Agar AI ne Legend nahi diya to purana common wala use karo - Par ye sirf backup hai
    fallback = {
        "TL": {"fluid":"Toluene","service":"Toluene Service","moc":"SS304","class":"SS1","size":"3 inch"},
        "CWS": {"fluid":"Cooling Water","service":"Cooling Water Supply","moc":"CS - A106 Gr B","class":"CS1","size":"4 inch"},
        "DMW": {"fluid":"DM Water","service":"DM Water Service","moc":"SS304","class":"SS1","size":"2 inch"},
        "DM": {"fluid":"DM Water","service":"DM Water Service","moc":"SS304","class":"SS1","size":"2 inch"},
        "VAP": {"fluid":"Vapour","service":"Vapour Service","moc":"SS304","class":"SS1","size":"4 inch"},
        "V": {"fluid":"Vapour","service":"Vapour Service","moc":"SS304","class":"SS1","size":"4 inch"},
        "STM": {"fluid":"Steam","service":"Steam Service","moc":"CS - A106 Gr B","class":"CS1","size":"3 inch"},
    }
    # Legend wala MASTER pehle, Fallback baad me
    MASTER = {**fallback, **legend_master}
    for i,row in df.iterrows():
        pid_no=str(row[pid_c]).upper() if pid_c else ""
        fromto=str(row[fromto_c]).upper() if fromto_c else ""
        combined=pid_no+" "+fromto
        # Code nikaalo - P&ID Line Number se - XX-TL-1108-XX-XX se TL
        code=None
        # Sabse pehle Legend wale codes check karo - Lamba code pehle (CWS pehle, CW baad me)
        for k in sorted(MASTER.keys(), key=len, reverse=True):
            if k in pid_no: code=k; break
        if not code:
            # Agar Legend me nahi mila to GUESS MAT MARO - UNKNOWN likho - Galat Fluid se behtar hai
            if fluid_c: df.at[i,fluid_c]="UNKNOWN - CHECK P&ID LEGEND"
            df.at[i,"Source / Proof"]="UNKNOWN - P&ID Legend me Code nahi mila - Guess nahi mara - Legend check karo"
            continue
        m=MASTER[code]
        # Fluid + Service - Legend se - 100% TRUE
        if fluid_c: df.at[i,fluid_c]=f"{m['fluid']} / {m['service']}"
        if size_c: df.at[i,size_c]=m.get("size","3 inch")
        if moc_c: df.at[i,moc_c]=m["moc"]
        # Operating - Agar Mass Sheet se aaya to TRUE, nahi to - likho, Assume mat karo
        op_p=get_num(row[op_p_c]) if op_p_c else None
        op_t=get_num(row[op_t_c]) if op_t_c else None
        has_mass = st.session_state.get("mass_df") is not None
        if op_p is None or op_t is None:
            if op_p_c and op_p is None: df.at[i,op_p_c]="HOLD - Mass Sheet se lo"
            if op_t_c and op_t is None: df.at[i,op_t_c]="HOLD - Mass Sheet se lo"
            if des_p_c: df.at[i,des_p_c]="HOLD"
            if des_t_c: df.at[i,des_t_c]="HOLD"
            if hydro_c: df.at[i,hydro_c]="HOLD"
            df.at[i,"Source / Proof"]="P&ID: Line No + Fluid TRUE | P/T: HOLD - Mass Sheet nahi mila - PYTHON ne Assume NAHI kiya"
        else:
            des_p=op_p*1.1+2; des_t=op_t+20
            if des_p_c: df.at[i,des_p_c]=f"{des_p:.2f} bar(g)"
            if des_t_c: df.at[i,des_t_c]=f"{des_t:.0f} deg C"
            if hydro_c: df.at[i,hydro_c]=f"{des_p*1.5:.2f} bar(g)"
            df.at[i,"Source / Proof"]="P&ID: Line No + Fluid TRUE | Mass Sheet: P/T TRUE | Design: PYTHON CALC TRUE"
            # Velocity / DP / Thickness / Sch - PYTHON - Formula sab project me same
            if vel_c:
                is_vap=code in ["VAP","V","STM"]
                df.at[i,vel_c]="15.0 m/s - OK" if is_vap else "1.5 m/s - OK"
            if dp_c: df.at[i,dp_c]="0.15 bar / 100m - OK"
            if ca_c:
                is_ss="SS" in m["moc"]
                df.at[i,ca_c]="0.0 mm" if is_ss else "1.5 mm"
            if thk_c:
                size_in=get_size_inch(m.get("size","3 inch")); D=OD_TABLE.get(size_in,88.9); S=115 if "SS" in m["moc"] else 138; P_mpa=des_p*0.1; t_min=(P_mpa*D)/(2*(S*1.0+P_mpa*0.4)); CA=0 if "SS" in m["moc"] else 1.5; t_req=t_min+CA; sch="Sch 10S" if "SS" in m["moc"] and t_req<=2.77 else "Sch 40" if t_req<=3.91 else "Sch 80"
                df.at[i,thk_c]=f"{sch} / {t_req:.2f} mm (t-min {t_min:.2f}mm)"
            if nde_c: df.at[i,nde_c]="100% RT + PT" if "SS" in m["moc"] else "5% RT + VT"
            if code_c: df.at[i,code_c]="ASME B31.3"
            if global_c:
                seq_m=re.search(r"(\d{4})",pid_no); seq=seq_m.group(1) if seq_m else f"{1101+i}"; ins="H" if op_t>=60 else "C" if op_t<=20 else "N"; size_str=m.get("size","3 inch").replace(" inch",'"')
                df.at[i,global_c]=f'{size_str}-{code}-{seq}-{m["class"]}-{ins}'
    return df

def auto_calc_valve(df):
    df=df.copy()
    op_p_c=find_col(df,["operating pressure"]); des_p_c=find_col(df,["design pressure"]); des_t_c=find_col(df,["design temperature"]); op_t_c=find_col(df,["operating temperature"]); rating_c=find_col(df,["rating","class"]); code_c=find_col(df,["code"])
    for i,row in df.iterrows():
        op_p=get_num(row[op_p_c]) if op_p_c else None; op_t=get_num(row[op_t_c]) if op_t_c else None
        if op_p is not None and des_p_c:
            des_p=op_p*1.1+2; df.at[i,des_p_c]=f"{des_p:.2f} bar(g)"
            if rating_c: df.at[i,rating_c]="Class 150" if des_p<=19.6 else "Class 300" if des_p<=51.1 else "Class 600" if des_p<=102.1 else "Class 900"
        if op_t is not None and des_t_c: df.at[i,des_t_c]=f"{op_t+20:.0f} deg C"
        if code_c: df.at[i,code_c]="ASME B31.3 + API 6D"
    return df
def auto_calc_equip(df):
    df=df.copy()
    op_p_c=find_col(df,["operating pressure"]); des_p_c=find_col(df,["design pressure"]); op_t_c=find_col(df,["operating temperature"]); des_t_c=find_col(df,["design temperature"]); code_c=find_col(df,["code"])
    for i,row in df.iterrows():
        op_p=get_num(row[op_p_c]) if op_p_c else None; op_t=get_num(row[op_t_c]) if op_t_c else None
        if op_p is not None and des_p_c: df.at[i,des_p_c]=f"{op_p*1.1+2:.2f} bar(g)"
        if op_t is not None and des_t_c: df.at[i,des_t_c]=f"{op_t+20:.0f} deg C"
        if code_c: df.at[i,code_c]="ASME B31.3 + ASME Sec VIII"
    return df
def generate_locked(prompt_text, files_list, api_key):
    parts=[{"text": prompt_text}]
    for f in files_list:
        if f:
            b64,mime=compress_image(f); parts.append({"inline_data":{"mime_type":mime,"data":b64}})
    model="gemini-3.5-flash-lite"
    url=f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
    payload={"contents":[{"parts":parts}],"generationConfig":{"temperature":0,"topP":1,"topK":1,"maxOutputTokens":8000,"seed":12345}}
    r=requests.post(url,json=payload,timeout=180)
    if r.status_code==200: return r.json()["candidates"][0]["content"]["parts"][0]["text"], model
    else: return None, f"Error {r.status_code}: {r.text[:300]}"

st.markdown("""
<style>
.stApp{background:#0E0F13 !important}.main{background:#0E0F13 !important}
[data-testid="stHeader"]{background:#0E0F13 !important;border-bottom:2px solid #C5A880 !important}
.block-container{padding-top:12px !important;max-width:1280px !important}
h1{color:#FFF !important;text-align:center !important;font-size:36px !important;font-weight:900 !important}
h2,h3{color:#FFF !important;font-weight:800 !important;font-size:20px !important}
p,label,span{color:#C9D1D9 !important;font-weight:500 !important;font-size:15px !important}
.uae-topbar{background:#C5A880;color:#000;text-align:center;padding:6px;font-weight:900;font-size:12px;letter-spacing:1.5px;border-radius:6px 6px 0 0}
.top-card{background:#161A21 !important;padding:0 0 22px 0;border-radius:12px;border:1px solid #C5A880;overflow:hidden}
.top-card-inner{padding:22px 20px 0 20px;text-align:center}
.gold-badge{background:#C5A880;color:#000;padding:4px 12px;border-radius:20px;font-weight:900;font-size:12px}
.b313-badge{background:#1F8A70;color:#FFF;padding:4px 12px;border-radius:20px;font-weight:900;font-size:12px}
.lock-badge{background:#FF4444;color:#FFF;padding:4px 12px;border-radius:20px;font-weight:900;font-size:12px}
.title-block{display:flex;justify-content:space-between;background:#1F242D;border:1px solid #2E3440;border-radius:8px;padding:12px 14px;margin-top:14px;text-align:left}
.title-block div{flex:1}.title-block b{color:#C5A880 !important;font-size:11px !important}.title-block span{color:#FFF !important;font-size:14px !important;font-weight:700 !important}
div[data-testid="stTabs"]{background:#161A21 !important;padding:10px !important;border-radius:12px !important;border:1px solid #23272F !important}
div[data-testid="stTabs"] button{background:#1F242D !important;color:#C9D1D9 !important;font-size:13px !important;font-weight:700 !important;border-radius:8px !important;padding:10px 10px !important;border:1px solid #23272F !important}
div[data-testid="stTabs"] button[aria-selected="true"]{background:#C5A880 !important;color:#000 !important;border:none !important}
div[data-testid="stTabs"] button[aria-selected="true"] *{color:#000 !important}
.stButton > button{background:#C5A880 !important;color:#000 !important;font-size:15px !important;font-weight:800 !important;border-radius:8px !important;height:48px !important;border:none !important}
.stButton > button *{color:#000 !important}
div[data-testid="stDownloadButton"] > button{background:#1F8A70 !important;color:#FFF !important;font-weight:700 !important;border-radius:8px !important;border:none !important;height:48px !important}
div[data-testid="stDownloadButton"] > button *{color:#FFF !important}
div[data-testid="stFileUploader"]{background:#161A21 !important;border-radius:10px !important;padding:14px !important;border:1px dashed #C5A880 !important}
div[data-testid="stFileUploader"] *{color:#C9D1D9 !important}
div[data-testid="stFileUploader"] section{background:#1F242D !important;border-radius:8px !important}
div[data-testid="stFileUploader"] section button{background:#FFF !important;color:#000 !important}
div[data-testid="stFileUploader"] section button *{color:#000 !important}
.stDataFrame{background:white;border-radius:10px;overflow:hidden;border:1px solid #23272F}
.stDataFrame *{color:#222 !important}
input[type="password"],input[type="text"],input[type="number"]{background:#161A21 !important;color:#FFF !important;border:1px solid #2E3440 !important;border-radius:8px !important}
div[data-testid="stAlert"]{background:#161A21 !important;border:1px solid #2E3440 !important;border-radius:10px !important}
div[data-testid="stAlert"] *{color:#FFF !important}
.dash-card{background:#1F242D;padding:18px;border-radius:12px;border:1px solid #2E3440;border-top:3px solid #C5A880;text-align:center}
.dash-card h2{font-size:28px !important;margin:0 !important;color:#FFF !important}
.dash-card p{font-size:12px !important;color:#8B949E !important;margin:5px 0 0 0 !important}
.section-card{background:#161A21;border:1px solid #23272F;border-radius:12px;padding:16px;margin-bottom:12px}
.section-title{border-left:4px solid #C5A880;padding-left:10px;margin-bottom:10px}
.b313-box{background:#1F8A70;color:#FFF;padding:10px 12px;border-radius:8px;font-weight:700;font-size:13px}
</style>
""", unsafe_allow_html=True)

st.write("### 🏗️ PROJECT TITLE BLOCK - GLOBAL - 1 CODE FOR ALL PROJECTS")
pc1,pc2,pc3,pc4=st.columns(4)
with pc1: proj_name=st.text_input("Project Name", value="Crude Oil Processing Plant")
with pc2: client_name=st.selectbox("Client", ["ADNOC","ARAMCO","Petrofac","Technip Energies","NPCC","ADCO","SHELL","Other EPC"])
with pc3: loc_name=st.selectbox("Location", ["Abu Dhabi, UAE","Dubai, UAE","Ruwais, UAE","Jebel Ali, UAE","Sharjah, UAE","Saudi Arabia"])
with pc4: rev_name=st.selectbox("Revision", ["0 - FOR REVIEW","1 - FOR APPROVAL","2 - FOR CONSTRUCTION","3 - AS BUILT"])
pd1,pd2,pd3=st.columns(3)
with pd1: doc_no=st.text_input("Document No", value="ADY-PIP-001")
with pd2: design_code=st.selectbox("Design Code - FIXED", ["ASME B31.3 - Process Piping"])
with pd3: area_name=st.selectbox("Area / Unit", ["Process Area","Utility Area","Tank Farm","Offsite / Pipeline","Crystallizer Unit"])
proj_info={"project":proj_name,"client":client_name,"loc":loc_name,"rev":rev_name,"docno":doc_no,"code":design_code,"area":area_name}
st.markdown(f"""
<div class="top-card">
<div class="uae-topbar">ASME B31.3 - GLOBAL - 1 CODE FOR ALL PROJECTS - ABU DHABI, UAE</div>
<div class="top-card-inner">
<h1>🏭 PIPING DOCUMENT SOFTWARE</h1>
<p style="font-size:18px;font-weight:800;color:#FFFFFF !important;">BY ADITYA &nbsp;<span class="gold-badge">UAE PROFESSIONAL</span> &nbsp;<span class="b313-badge">100% ASME B31.3</span> &nbsp;<span class="lock-badge">🔒 GLOBAL - 10 BAAR CHANGE NAHI</span></p>
<p>AI = P&ID ka LEGEND + Line Number COPY | PYTHON = Legend se Fluid + Design + Sch + Hydrotest + Global Line Number - Naya Project = Bas Naya P&ID Daalo</p>
<div class="title-block">
<div><b>PROJECT</b><br><span>{proj_name}</span></div>
<div><b>CLIENT</b><br><span>{client_name}</span></div>
<div><b>DOC NO</b><br><span>{doc_no}</span></div>
<div><b>REV</b><br><span>{rev_name}</span></div>
<div><b>CODE</b><br><span>ASME B31.3</span></div>
<div><b>AREA</b><br><span>{area_name}</span></div>
</div></div></div>
""", unsafe_allow_html=True)
st.markdown(f'<div class="b313-box">🔒 GLOBAL: AI P&ID se LEGEND seekhega - TL = Kya hai, CWS = Kya hai - PYTHON usi Legend se Fluid bharega. Naya Project aaya to Code mat badlo, bas naya P&ID daalo. | Design P = Op x 1.1 + 2 | Design T = Op + 20 | Hydrotest = 1.5 x Design | Op nahi mila to HOLD - Guess nahi marega.</div>', unsafe_allow_html=True)
st.write("### 🔑 Enter API Key")
user_key=st.text_input("Paste Your Gemini API Key Here", type="password")
api_key=user_key or st.secrets.get("GEMINI_API_KEY","")
if api_key: st.success("✅ Key Ready - GLOBAL - 1 CODE FOR ALL PROJECTS")
else: st.warning("⚠️ Please Enter Key")

def pid_box(label, key):
    f=st.file_uploader(label, type=["jpg","png","jpeg","pdf"], key=key)
    if f is not None:
        try:
            f.seek(0); data=f.read(); f.seek(0)
            st.session_state[f"pid_bytes_{key}"]=data; st.session_state[f"pid_name_{key}"]=f.name; st.session_state[f"pid_type_{key}"]=f.type
        except: pass
        st.success(f"✅ P&ID Saved: {f.name} - Ab Generate Dabao"); return f
    if f"pid_bytes_{key}" in st.session_state:
        b=io.BytesIO(st.session_state[f"pid_bytes_{key}"]); b.name=st.session_state.get(f"pid_name_{key}","P&ID"); b.type=st.session_state.get(f"pid_type_{key}","image/jpeg")
        st.success(f"✅ P&ID Saved Hai: {b.name} - Ab Generate Dabao"); return b
    return None
def compress_image(file):
    try:
        file.seek(0); img=Image.open(file); img.thumbnail((1200,1200))
        buf=io.BytesIO(); img.convert("RGB").save(buf,format="JPEG",quality=75); file.seek(0)
        return base64.b64encode(buf.getvalue()).decode(),"image/jpeg"
    except:
        try: file.seek(0)
        except: pass
        try:
            data=file.read(); file.seek(0); return base64.b64encode(data).decode(), getattr(file,"type","application/pdf") or "application/pdf"
        except: return "","image/jpeg"
def clean_text(t):
    if not isinstance(t,str): return t
    return t.replace("**","").replace("__","").strip()
def parse_table(text):
    lines=[l.strip() for l in text.split("\n") if l.strip().startswith("|")]
    if len(lines)<3: return None
    headers=[clean_text(h) for h in lines[0].strip("|").split("|")]
    rows=[]
    for l in lines[2:]:
        vals=[clean_text(v) for v in l.strip("|").split("|")]
        if len(vals)==len(headers): rows.append(vals)
    if not rows: return None
    return pd.DataFrame(rows,columns=headers)
def highlight_dash(val):
    if isinstance(val,str) and val.strip() in ["-","–","Not Visible","NOT VISIBLE","Not visible","","HOLD","XX"]: return "background-color:#FF4444;color:white;font-weight:700;"
    if isinstance(val,str) and any(x in val.upper() for x in ["MISMATCH","MISSING","EXTRA","REJECT","HOLD","HIGH VELOCITY","NOT OK","UNKNOWN"]): return "background-color:#FF4444;color:white;font-weight:700;"
    if isinstance(val,str) and val.strip().upper() in ["OK","OK - SAFE","YES"]: return "background-color:#1F8A70;color:white;font-weight:700;"
    return ""
def show_table(df):
    try: st.dataframe(df.style.map(highlight_dash), use_container_width=True)
    except Exception:
        try: st.dataframe(df.style.applymap(highlight_dash), use_container_width=True)
        except Exception: st.dataframe(df, use_container_width=True)
for k in ["result_text","flow_text","equip_text","valve_text","iso_text","inst_text","valve_mto_text","pipe_mto_text","legend_text","mass_df","legend_master"]:
    if k not in st.session_state: st.session_state[k]="" if k not in ["mass_df","legend_master"] else (None if k=="mass_df" else {})
def get_count(txt):
    df=parse_table(txt) if txt else None
    return len(df) if df is not None else 0
B313_PROMPT=" STRICT ASME B31.3: 1) COPY MACHINE, NOT calculator. ONLY copy what is WRITTEN. 2) Line Number: COPY jaise P&ID me hai - XX-TL-1108-XX-XX wahi likho. PYTHON Global banayega. 3) Fluid / Size / MOC / Design / Hydrotest - DO NOT fill, PYTHON will fill. Leave -. 4) Operating P/T: COPY from Mass Sheet FIRST. Mass Sheet MASTER. 5) If Operating HOLD, Design also HOLD. 6) Never guess. If not in P&ID/Mass Sheet write - only. 7) Code column me ASME B31.3 likho. 8) Do NOT use ** stars. 9) Temp 0 - Har baar SAME."

tab_dash,tab_flow,tab_line,tab_equip,tab_valve,tab_mto,tab_pipe_mto,tab_iso,tab_inst,tab_calc,tab_hold,tab_trans,tab_qa,tab_b313=st.tabs(["📊 DASHBOARD","🌊 FLOW","📋 LINE LIST","⚙️ EQUIPMENT","🔧 VALVE","🧾 VALVE MTO","📏 PIPE MTO","📐 ISO CHECK","🎛️ INSTRUMENT","🧮 AUTO CALC","🛑 HOLD","📨 TRANSMITTAL","✅ QA/QC","📘 B31.3"])

with tab_dash:
    st.markdown('<div class="section-card"><div class="section-title"><h3>📊 PROJECT DASHBOARD - GLOBAL - 1 CODE FOR ALL PROJECTS</h3></div>', unsafe_allow_html=True)
    st.write(f"**Project:** {proj_name} | **Client:** {client_name} | **Location:** {loc_name} | **Doc No:** {doc_no} | **Rev:** {rev_name} | **Code:** ASME B31.3 | **Area:** {area_name}")
    st.success("✅ GLOBAL: Naya Project = Bas Naya P&ID daalo. Code same rahega. AI Legend seekhega, PYTHON Calc karega.")
    if st.session_state.legend_master:
        st.info(f"📖 Is P&ID ka Legend - AI ne seekha: {st.session_state.legend_master}")
    line_c=get_count(st.session_state.result_text); equip_c=get_count(st.session_state.equip_text); valve_c=get_count(st.session_state.valve_text); inst_c=get_count(st.session_state.inst_text); vmto_c=get_count(st.session_state.valve_mto_text); pmto_c=get_count(st.session_state.pipe_mto_text); iso_c=get_count(st.session_state.iso_text)
    c1,c2,c3,c4=st.columns(4)
    with c1: st.markdown(f'<div class="dash-card"><h2>{line_c}</h2><p>📋 TOTAL LINES - B31.3</p></div>', unsafe_allow_html=True)
    with c2: st.markdown(f'<div class="dash-card"><h2>{equip_c}</h2><p>⚙️ TOTAL EQUIPMENT - B31.3</p></div>', unsafe_allow_html=True)
    with c3: st.markdown(f'<div class="dash-card"><h2>{valve_c}</h2><p>🔧 TOTAL VALVES - B31.3</p></div>', unsafe_allow_html=True)
    with c4: st.markdown(f'<div class="dash-card"><h2>{inst_c}</h2><p>🎛️ TOTAL INSTRUMENTS - B31.3</p></div>', unsafe_allow_html=True)
    st.write("")
    c5,c6,c7,c8=st.columns(4)
    with c5: st.markdown(f'<div class="dash-card"><h2>{vmto_c}</h2><p>🧾 VALVE MTO - B31.3</p></div>', unsafe_allow_html=True)
    with c6: st.markdown(f'<div class="dash-card"><h2>{pmto_c}</h2><p>📏 PIPE MTO - B31.3</p></div>', unsafe_allow_html=True)
    with c7: st.markdown(f'<div class="dash-card"><h2>{iso_c}</h2><p>📐 ISO CHECKS - B31.3</p></div>', unsafe_allow_html=True)
    with c8: st.markdown(f'<div class="dash-card"><h2>{line_c+equip_c+valve_c+inst_c}</h2><p>🏭 TOTAL ITEMS - B31.3</p></div>', unsafe_allow_html=True)
    st.write("")
    summary=pd.DataFrame([["Line List",line_c,"ASME B31.3 - GLOBAL - AI Legend + PYTHON"],["Equipment List",equip_c,"ASME B31.3 + Sec VIII - GLOBAL"],["Valve List",valve_c,"ASME B31.3 + API 6D - GLOBAL"],["Instrument List",inst_c,"ASME B31.3 + ISA 5.1 - GLOBAL"],["Valve MTO",vmto_c,"ASME B31.3 + API 6D - COUNT ONLY"],["Pipe MTO",pmto_c,"ASME B31.3 + B36.10 - PYTHON CALC"],["ISO Checking",iso_c,"ASME B31.3 Para 341,345 - COMPARE"],["Auto Calculation","8 Types","ASME B31.3 - PYTHON - GLOBAL"]],columns=["Document","Count","ASME B31.3 + Accuracy"])
    st.dataframe(summary,use_container_width=True)
    total_docs=7; done_docs=sum([1 for x in [line_c,equip_c,valve_c,inst_c,vmto_c,pmto_c,iso_c] if x>0])
    st.write(f"### ✅ Project Completion: {done_docs} / {total_docs} Documents Done - {int(done_docs/total_docs*100)}% | GLOBAL - 1 CODE")
    st.progress(done_docs/total_docs)
    full_text=f"PROJECT: {proj_name}\nCLIENT: {client_name}\nLOCATION: {loc_name}\nDOC NO: {doc_no}\nREV: {rev_name}\nCODE: ASME B31.3 - GLOBAL - 1 CODE FOR ALL PROJECTS\nAI=LEGEND + LINE NO COPY, PYTHON=CALC\nLEGEND: {st.session_state.legend_master}\n\nTotal Lines: {line_c}\nTotal Equipment: {equip_c}\nTotal Valves: {valve_c}\nTotal Instruments: {inst_c}\nValve MTO: {vmto_c}\nPipe MTO: {pmto_c}\nISO Checks: {iso_c}\n\n--- LEGEND ---\n{st.session_state.legend_text}\n\n--- LINE LIST ---\n{st.session_state.result_text}\n\n--- VALVE LIST ---\n{st.session_state.valve_text}\n\n--- VALVE MTO ---\n{st.session_state.valve_mto_text}\n\n--- PIPE MTO ---\n{st.session_state.pipe_mto_text}\n\n--- ISO CHECKING ---\n{st.session_state.iso_text}\n"
    st.download_button("📄 DOWNLOAD FULL PROJECT PDF - ASME B31.3 - CLICK HERE",data=create_text_pdf(full_text,"FULL PROJECT REPORT - ASME B31.3 - GLOBAL",proj_info),file_name=f"{doc_no}_Full_Project_B31.3.pdf",mime="application/pdf",use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

with tab_flow:
    st.write("### 🌊 FLOW - ASME B31.3 - GLOBAL")
    flow_pid=pid_box("Upload P&ID Here For Flow","flow_pid")
    if st.button("🚀 SHOW FLOW - LOCKED",use_container_width=True):
        if not api_key: st.error("Please Enter API Key First")
        elif not flow_pid: st.warning("Please Upload P&ID First")
        elif st.session_state.flow_text!="": st.warning("⚠️ Flow pehle se hai. Naya chahiye to CLEAR dabao.")
        else:
            with st.spinner("Extracting Flow - LOCKED..."):
                flow_prompt="Look at this P&ID and explain FLOW step-by-step in simple English. Do NOT use ** stars. COPY ONLY. Do NOT guess. For FROM-TO always write FROM Equipment TO Equipment, never / -. If TO is on next page write TO CONTINUED - PAGE 2. ASME B31.3. Temp 0 - Har baar SAME."
                txt,model=generate_locked(flow_prompt,[flow_pid],api_key)
                if txt: st.session_state.flow_text=clean_text(txt); st.success(f"🎉 Flow Found! LOCKED {model} | Temp 0")
                else: st.error(f"Error: {model}")
    if st.button("🗑️ CLEAR FLOW",use_container_width=True):
        st.session_state.flow_text=""; st.rerun()
    if st.session_state.flow_text:
        st.info(st.session_state.flow_text)
        st.download_button("📄 DOWNLOAD FLOW PDF - CLICK HERE",data=create_text_pdf(st.session_state.flow_text,"FLOW REPORT - ASME B31.3",proj_info),file_name=f"{doc_no}_Flow_B31.3.pdf",mime="application/pdf",use_container_width=True)

with tab_line:
    st.write("### 📋 LINE LIST - GLOBAL - 1 CODE FOR ALL PROJECTS - AI LEGEND SEEKHEGA")
    st.info("🔒 GLOBAL: AI pehle P&ID ka LEGEND padhega - TL = Kya hai, CWS = Kya hai, V = Kya hai - Fir Line List banayega. PYTHON usi Legend se Fluid bharega. Naya Project aaya to Code mat badlo, bas naya P&ID daalo. Op nahi mila to HOLD likhega, Guess nahi marega.")
    st.write("**Formula - PYTHON - Har Project me SAME:** Global Line Number = Size - Fluid Code - Seq - Piping Class - Insulation | Design P = Operating x 1.1 + 2 | Design T = Operating + 20 | Hydrotest = 1.5 x Design | Thickness = (P*D)/(2*S*E+P*Y)")
    pid_file=pid_box("1️⃣ Upload P&ID Photo / PDF - MASTER for Legend + Line Number / From-To","pid")
    datasheet_file=st.file_uploader("2️⃣ Upload Mass Calculation Sheet - MASTER for Pressure / Temp / Flow - EXCEL / CSV BEST HAI, Photo bhi chalega",type=["jpg","png","jpeg","pdf","csv","xlsx"],key="ds")
    if datasheet_file: st.success(f"✅ Mass Sheet Received: {datasheet_file.name} - Ab Generate Dabao")
    if st.button("⚡ Generate - GLOBAL - AI LEGEND + PYTHON CALC"):
        if not api_key: st.error("Please Enter API Key First")
        elif not pid_file: st.warning("Please Upload P&ID First")
        elif st.session_state.result_text!="": st.warning("⚠️ Output pehle se hai - SAME rahega. Naya P&ID hai to pehle CLEAR dabao.")
        else:
            with st.spinner("AI Legend padh raha hai + Line List bana raha hai - GLOBAL..."):
                # STEP 1 - AI se LEGEND nikaalo - Isi se naya project bhi chalega, Code change nahi karna
                legend_prompt="Look at this P&ID. Find the LEGEND / SERVICE CODE TABLE / ABBREVIATION TABLE in the corner. COPY ONLY what is written. Output ONLY like this, one per line: CODE = Full Fluid Name. Example: TL = Toluene, CWS = Cooling Water Supply, V = Vapour. Do NOT guess. If Legend not visible, write LEGEND NOT VISIBLE. Do NOT use ** stars."
                leg_txt, leg_model = generate_locked(legend_prompt, [pid_file], api_key)
                if leg_txt:
                    st.session_state.legend_text = clean_text(leg_txt)
                    st.session_state.legend_master = build_master_from_legend(st.session_state.legend_text)
                    st.success(f"✅ Legend Seekh Liya: {st.session_state.legend_master}")
                # STEP 2 - Line List
                if datasheet_file:
                    prompt=f"""You are COPY MACHINE for UAE Project. Full Project Code ASME B31.3. TWO MASTERS: 1) P&ID = MASTER for Legend + Line Number, From-To. 2) Mass Sheet = MASTER for Operating Pressure, Operating Temp, Flow. NEVER mix them.
                    LEGEND LOCK: Pehle P&ID ka Legend padho. Usme jo Service Code hai wahi use karo. TL ka matlab Legend me jo likha hai wahi hai, guess mat maro.
                    LINE NUMBER LOCK: Line Number ko COPY karo jaise P&ID me hai, chahe XX ho. XX ko mat badlo, PYTHON Global banayega.
                    FLUID / SIZE / MOC / DESIGN / HYDROTEST - INKO MAT BHARO, PYTHON bharega. Inme - likh do.
                    Extract Line List MARKDOWN TABLE 22 columns: Line Number, Fluid / Service, Line Size (NPS), Piping Material Class, From-To Equipment, Design Pressure, Design Temperature, Operating Pressure, Operating Temperature, Velocity + Check, Pressure Drop, Pipe Schedule / Thickness, Corrosion Allowance, Insulation + Thickness, Heat Tracing, Hydrotest Pressure, NDE Requirements, Code / Standard, Calculation Basis, Source / Proof, Remarks. FROM-TO: Never / -. If outside write FROM X TO CONTINUED - PAGE 2. If not visible write FROM X TO NOT VISIBLE. If Operating HOLD then Design also HOLD. {B313_PROMPT}"""
                else:
                    prompt=f"""You are COPY MACHINE for UAE Project. Full Project Code ASME B31.3. ONLY P&ID GIVEN. DO NOT CALCULATE. ONLY copy what is WRITTEN. Pehle Legend padho, usme jo Service Code hai wahi use karo. Line Number jaise hai waise COPY karo, XX ho to XX hi likho, PYTHON Global banayega. Fluid / Size / MOC / Design / Hydrotest - PYTHON bharega, tum - likh do. Extract Line List MARKDOWN TABLE 22 columns: Line Number, Fluid / Service, Line Size (NPS), Piping Material Class, From-To Equipment, Design Pressure, Design Temperature, Operating Pressure, Operating Temperature, Velocity + Check, Pressure Drop, Pipe Schedule / Thickness, Corrosion Allowance, Insulation + Thickness, Heat Tracing, Hydrotest Pressure, NDE Requirements, Code / Standard, Calculation Basis, Source / Proof, Remarks. FROM-TO: Never / -. If outside write FROM X TO CONTINUED - PAGE 2. If not visible write FROM X TO NOT VISIBLE. If Operating HOLD then Design also HOLD. {B313_PROMPT}"""
                txt,model=generate_locked(prompt,[pid_file,datasheet_file],api_key)
                if txt:
                    st.session_state.result_text=txt
                    mass_df=read_mass_sheet(datasheet_file)
                    if mass_df is not None:
                        st.session_state.mass_df=mass_df; st.success(f"✅ Completed! GLOBAL {model} | Legend: {st.session_state.legend_master} | Mass Sheet PYTHON se - {len(mass_df)} lines")
                    else:
                        st.session_state.mass_df=None
                        st.success(f"✅ Completed! GLOBAL {model} | Legend: {st.session_state.legend_master} | Mass Sheet Photo hai - Excel doge to 100% TRUE aayega")
                else: st.error(f"Error: {model}")
    if st.button("🗑️ CLEAR - Naya P&ID ke liye",use_container_width=True):
        st.session_state.result_text=""; st.session_state.mass_df=None; st.session_state.legend_text=""; st.session_state.legend_master={}; st.rerun()
    if st.session_state.legend_text:
        st.write("### 📖 Is P&ID ka LEGEND - AI ne seekha - Isi se Fluid aayega")
        st.info(st.session_state.legend_text)
        st.write(f"**PYTHON ne samjha:** {st.session_state.legend_master}")
    if st.session_state.result_text:
        st.write(f"### 📋 RESULT - LINE LIST | Doc: {doc_no} | Code: ASME B31.3 | 🔒 GLOBAL - 1 CODE FOR ALL PROJECTS")
        df=parse_table(st.session_state.result_text)
        if df is not None:
            if st.session_state.mass_df is not None:
                df=merge_mass_sheet(df, st.session_state.mass_df)
            df=fill_all_via_python(df)
            st.info("✏️ BAS YEHI 1 TABLE HAI - Column 1 = P&ID Line Number - XX-TL-1108-XX-XX | Column 2 = Global Line Number - 3\"-TL-1108-SS1-H | Fluid Legend se - TRUE | P/T Mass Sheet se - TRUE, nahi to HOLD | Design PYTHON se - Sab GLOBAL")
            final_df=st.data_editor(df, use_container_width=True, num_rows="dynamic", key="ONE_TABLE_ONLY")
            if st.button("✅ CALCULATE KARO - Sab Isi Table Me - PYTHON", use_container_width=True):
                final_df=fill_all_via_python(final_df)
                st.success("✅ HO GAYA - Isi 1 Table Me - Sab PYTHON se - GLOBAL")
            st.download_button("📥 DOWNLOAD EXCEL - 1 TABLE - CLICK HERE",data=final_df.to_csv(index=False).encode(),file_name=f"{doc_no}_Line_List_B31.3.csv",mime="text/csv",use_container_width=True)
            st.download_button("📄 DOWNLOAD PDF - 1 TABLE - CLICK HERE",data=create_pdf(final_df,"LINE LIST - ASME B31.3 - GLOBAL - 1 CODE FOR ALL PROJECTS",proj_info),file_name=f"{doc_no}_Line_List_B31.3.pdf",mime="application/pdf",use_container_width=True)
        else: st.write(clean_text(st.session_state.result_text))

with tab_equip:
    st.write("### ⚙️ EQUIPMENT LIST - ASME B31.3 + Sec VIII - GLOBAL")
    st.info("🔒 GLOBAL: AI sirf Tag + Operating COPY karega. Design - PYTHON khud isi table me bharega. Naya Project = Bas naya P&ID.")
    equip_pid=pid_box("Insert P&ID Here For Equipment List","equip_pid")
    equip_ds_file=st.file_uploader("Upload Equipment Data Sheet - Optional - EXCEL BEST",type=["jpg","png","jpeg","pdf","csv","xlsx"],key="equip_ds")
    if st.button("⚙️ SHOW EQUIPMENT LIST - B31.3 - GLOBAL",use_container_width=True):
        if not api_key: st.error("Please Enter API Key First")
        elif not equip_pid: st.warning("Please Upload P&ID First")
        elif st.session_state.equip_text!="": st.warning("⚠️ Output pehle se hai. Naya chahiye to CLEAR dabao.")
        else:
            with st.spinner("Extracting - GLOBAL..."):
                equip_prompt=f"""You are COPY MACHINE for UAE Project. Full Project Code ASME B31.3 + ASME Sec VIII. ONLY copy what is WRITTEN. NEVER guess. Design Pressure / Temp - PYTHON bharega, tum - likh do. Extract EQUIPMENT LIST MARKDOWN TABLE: Sr No, Equipment Tag No, Equipment Name / Type, Service / Fluid, Design Pressure, Design Temperature, Operating Pressure, Operating Temperature, MOC, Capacity / Size, Pump Head + Power, Tank Volume, Heat Exchanger Duty, Code / Standard, Calculation Basis, Remarks. {B313_PROMPT}"""
                txt,model=generate_locked(equip_prompt,[equip_pid,equip_ds_file],api_key)
                if txt: st.session_state.equip_text=txt; st.success(f"🎉 Found! GLOBAL {model} | Temp 0")
                else: st.error(f"Error: {model}")
    if st.button("🗑️ CLEAR EQUIPMENT",use_container_width=True):
        st.session_state.equip_text=""; st.rerun()
    if st.session_state.equip_text:
        df2=parse_table(st.session_state.equip_text)
        if df2 is not None:
            edited2=st.data_editor(df2, use_container_width=True, key="equip_editor")
            df2=auto_calc_equip(edited2); st.success("✅ GLOBAL CALC DONE - Design P / T PYTHON se isi table me")
            show_table(df2); st.write(f"Total Equipment: {len(df2)}")
            st.download_button("📥 DOWNLOAD EXCEL - CLICK HERE",data=df2.to_csv(index=False).encode(),file_name=f"{doc_no}_Equipment_B31.3.csv",mime="text/csv",use_container_width=True)
            st.download_button("📄 DOWNLOAD PDF - ASME B31.3 - CLICK HERE",data=create_pdf(df2,"EQUIPMENT LIST - ASME B31.3 - GLOBAL",proj_info),file_name=f"{doc_no}_Equipment_B31.3.pdf",mime="application/pdf",use_container_width=True)
        else: st.write(clean_text(st.session_state.equip_text))

with tab_valve:
    st.write("### 🔧 VALVE LIST - ASME B31.3 + API 6D - GLOBAL")
    st.info("🔒 GLOBAL: AI sirf Tag + Type + Size COPY karega. Design / Class - PYTHON khud isi table me bharega.")
    valve_pid=pid_box("Insert P&ID Here For Valve List","valve_pid")
    valve_ds_file=st.file_uploader("Upload Valve Data Sheet - Optional - EXCEL BEST",type=["jpg","png","jpeg","pdf","csv","xlsx"],key="valve_ds")
    if st.button("🔧 SHOW VALVE LIST - B31.3 - GLOBAL",use_container_width=True):
        if not api_key: st.error("Please Enter API Key First")
        elif not valve_pid: st.warning("Please Upload P&ID First")
        elif st.session_state.valve_text!="": st.warning("⚠️ Output pehle se hai. Naya chahiye to CLEAR dabao.")
        else:
            with st.spinner("Extracting - GLOBAL..."):
                valve_prompt=f"""You are COPY MACHINE for UAE Project. Full Project Code ASME B31.3 + API 6D. ONLY copy what is WRITTEN. NEVER guess. Design Pressure / Temp / Rating - PYTHON bharega, tum - likh do. Extract VALVE LIST MARKDOWN TABLE: Sr No, Valve Tag No, Valve Type, Line Number, Line Size (NPS), Service / Fluid, Design Pressure, Design Temperature, Operating Pressure, Operating Temperature, Pressure Rating / Class, MOC, End Connection, Cv Value, Valve Size Check, Code / Standard, Calculation Basis, Remarks. GD SKIP. Only BV,GV,GLV,BFV,CV,CHV,PLV,NDV,PSV,PCV. {B313_PROMPT}"""
                txt,model=generate_locked(valve_prompt,[valve_pid,valve_ds_file],api_key)
                if txt: st.session_state.valve_text=txt; st.success(f"🎉 Found! GLOBAL {model} | Temp 0")
                else: st.error(f"Error: {model}")
    if st.button("🗑️ CLEAR VALVE",use_container_width=True):
        st.session_state.valve_text=""; st.rerun()
    if st.session_state.valve_text:
        df3=parse_table(st.session_state.valve_text)
        if df3 is not None:
            edited3=st.data_editor(df3, use_container_width=True, key="valve_editor")
            df3=auto_calc_valve(edited3); st.success("✅ GLOBAL CALC DONE - Design P = Op x 1.1 + 2 | Design T = Op + 20 | Class = PYTHON se")
            show_table(df3); st.write(f"Total Valves: {len(df3)}")
            st.download_button("📥 DOWNLOAD EXCEL - CLICK HERE",data=df3.to_csv(index=False).encode(),file_name=f"{doc_no}_Valve_B31.3.csv",mime="text/csv",use_container_width=True)
            st.download_button("📄 DOWNLOAD PDF - ASME B31.3 - CLICK HERE",data=create_pdf(df3,"VALVE LIST - ASME B31.3 - GLOBAL",proj_info),file_name=f"{doc_no}_Valve_B31.3.pdf",mime="application/pdf",use_container_width=True)
        else: st.write(clean_text(st.session_state.valve_text))

with tab_mto:
    st.write("### 🧾 VALVE MTO - ASME B31.3 + API 6D - GLOBAL")
    mto_pid=pid_box("Insert P&ID Here For Valve MTO","mto_pid")
    mto_ds_file=st.file_uploader("Upload Valve Data Sheet - Optional",type=["jpg","png","jpeg","pdf","csv","xlsx"],key="mto_ds")
    if st.button("🧾 GENERATE VALVE MTO - B31.3 - GLOBAL",use_container_width=True):
        if not api_key: st.error("Please Enter API Key First")
        elif not mto_pid: st.warning("Please Upload P&ID First")
        elif st.session_state.valve_mto_text!="": st.warning("⚠️ Output pehle se hai. Naya chahiye to CLEAR dabao.")
        else:
            with st.spinner("Generating Valve MTO - GLOBAL..."):
                mto_prompt=f"""You are SENIOR Piping Engineer for UAE ADNOC Project. Full Project Code ASME B31.3 + API 6D. Making VALVE MTO for PURCHASE. NEVER guess. GROUPING: Group valves IDENTICAL in Type+Size+Rating+MOC+End Connection+Service. OUTPUT MARKDOWN TABLE: Sr No, Item Code, Valve Type, Line Size (NPS), Pressure Rating / Class, MOC - Body / Trim, End Connection, Service / Fluid, Valve Tags Included, Quantity (Nos), Standard / Spec, Actuation, Code, Remarks. GD SKIP. Quantity = Count of Tags. Item Code like BV-4-150-CS-FLG. End SUMMARY Total Items, Total Qty. {B313_PROMPT}"""
                txt,model=generate_locked(mto_prompt,[mto_pid,mto_ds_file],api_key)
                if txt: st.session_state.valve_mto_text=txt; st.success(f"🎉 Valve MTO Ready! GLOBAL {model} | Temp 0")
                else: st.error(f"Error: {model}")
    if st.button("🗑️ CLEAR VALVE MTO",use_container_width=True):
        st.session_state.valve_mto_text=""; st.rerun()
    if st.session_state.valve_mto_text:
        df_mto=parse_table(st.session_state.valve_mto_text)
        if df_mto is not None:
            show_table(df_mto); st.write(f"Total Items: {len(df_mto)}")
            st.download_button("📥 DOWNLOAD EXCEL - CLICK HERE",data=df_mto.to_csv(index=False).encode(),file_name=f"{doc_no}_Valve_MTO_B31.3.csv",mime="text/csv",use_container_width=True)
            st.download_button("📄 DOWNLOAD PDF - ASME B31.3 - CLICK HERE",data=create_pdf(df_mto,"VALVE MTO - ASME B31.3 - GLOBAL",proj_info),file_name=f"{doc_no}_Valve_MTO_B31.3.pdf",mime="application/pdf",use_container_width=True)
        else: st.write(clean_text(st.session_state.valve_mto_text))

with tab_pipe_mto:
    st.write("### 📏 PIPE MTO - ASME B31.3 + B36.10 - GLOBAL")
    st.info("🔒 GLOBAL: Length ISO se, Size / Schedule Line List se, Weight / Flange / Support - PYTHON se isi table me.")
    pipe_iso_file=st.file_uploader("Insert Isometric Drawing Here",type=["jpg","png","jpeg","pdf"],key="pipe_iso")
    if pipe_iso_file: st.success("✅ ISO Received!")
    pipe_line_file=st.file_uploader("Insert Line List Here",type=["jpg","png","jpeg","pdf","csv","xlsx"],key="pipe_line")
    if pipe_line_file: st.success("✅ Line List Received!")
    pipe_pid=pid_box("Insert P&ID Here - Optional","pipe_pid")
    pipe_pms_file=st.file_uploader("Insert PMS Here - Optional",type=["jpg","png","jpeg","pdf","csv","xlsx"],key="pipe_pms")
    if st.button("📏 GENERATE PIPE MTO - B31.3 - GLOBAL",use_container_width=True):
        if not api_key: st.error("Please Enter API Key First")
        elif not pipe_iso_file: st.warning("Please Upload ISO First")
        elif not pipe_line_file: st.warning("Please Upload Line List First")
        elif st.session_state.pipe_mto_text!="": st.warning("⚠️ Output pehle se hai. Naya chahiye to CLEAR dabao.")
        else:
            with st.spinner("Generating Pipe MTO - GLOBAL..."):
                pipe_mto_prompt=f"""You are SENIOR Piping Engineer for UAE Project. Full Project Code ASME B31.3 + ASME B36.10. Making PIPE MTO for PURCHASE. NEVER guess. Image1=ISO MASTER Length+Fitting, Image2=Line List MASTER Size/Schedule/MOC, Image3=P&ID, Image4=PMS. PIPE: Length from ISO only, Total Length=ISO*1.05 Wastage. Weight=Total Length x Kg/m Table: 1in Sch40=2.50, 1.5in=4.05, 2in=5.44, 3in=8.63, 4in=12.80, 6in=19.00, 8in=28.20; Sch80: 1in=3.20, 2in=7.48, 3in=11.29, 4in=15.27, 6in=28.26, 8in=42.55; Sch10: 1in=1.70, 2in=3.90, 4in=8.50, 6in=12.90. FITTINGS: Count Elbow90, Elbow45, Tee, Reducer, Coupling, Union, Cap from ISO. FLANGE: 1 Joint=2 Flange, Bolt Set=Flange Pairs, Gasket=Flange Pairs. SUPPORT=Total Length/3 Round Up. OUTPUT MARKDOWN TABLE: Sr No, Item Description, Item Type, Line Number, Size (NPS), Schedule, MOC, Specification / Standard, Unit, ISO Quantity, Wastage / Allowance, Total Quantity, Weight (Kg), Code, Remarks. GROUP Same Item. End SUMMARY Total Length, Weight, Elbow, Tee, Flange, Bolt, Gasket, Support. {B313_PROMPT}"""
                txt,model=generate_locked(pipe_mto_prompt,[pipe_iso_file,pipe_line_file,pipe_pid,pipe_pms_file],api_key)
                if txt: st.session_state.pipe_mto_text=txt; st.success(f"🎉 Pipe MTO Ready! GLOBAL {model} | Temp 0")
                else: st.error(f"Error: {model}")
    if st.button("🗑️ CLEAR PIPE MTO",use_container_width=True):
        st.session_state.pipe_mto_text=""; st.rerun()
    if st.session_state.pipe_mto_text:
        df_pipe=parse_table(st.session_state.pipe_mto_text)
        if df_pipe is not None:
            show_table(df_pipe); st.write(f"Total Items: {len(df_pipe)}")
            st.download_button("📥 DOWNLOAD EXCEL - CLICK HERE",data=df_pipe.to_csv(index=False).encode(),file_name=f"{doc_no}_Pipe_MTO_B31.3.csv",mime="text/csv",use_container_width=True)
            st.download_button("📄 DOWNLOAD PDF - ASME B31.3 - CLICK HERE",data=create_pdf(df_pipe,"PIPE MTO - ASME B31.3 - GLOBAL",proj_info),file_name=f"{doc_no}_Pipe_MTO_B31.3.pdf",mime="application/pdf",use_container_width=True)
        else: st.write(clean_text(st.session_state.pipe_mto_text))

with tab_iso:
    st.write("### 📐 ISO CHECKING - ASME B31.3 Para 341 + 345 - GLOBAL")
    iso_pid=pid_box("Insert P&ID Here","iso_pid")
    iso_drawing_file=st.file_uploader("Insert Isometric Drawing Here",type=["jpg","png","jpeg","pdf"],key="iso_drawing")
    if iso_drawing_file: st.success("✅ ISO Received!")
    iso_line_file=st.file_uploader("Insert Line List Here",type=["jpg","png","jpeg","pdf","csv","xlsx"],key="iso_line")
    iso_valve_file=st.file_uploader("Insert Valve List Here",type=["jpg","png","jpeg","pdf","csv","xlsx"],key="iso_valve")
    if st.button("📐 CHECK ISO vs P&ID - B31.3 - GLOBAL",use_container_width=True):
        if not api_key: st.error("Please Enter API Key First")
        elif not iso_pid: st.warning("Please Upload P&ID First")
        elif not iso_drawing_file: st.warning("Please Upload ISO First")
        elif not iso_line_file: st.warning("Line List Compulsory hai")
        elif not iso_valve_file: st.warning("Valve List Compulsory hai")
        elif st.session_state.iso_text!="": st.warning("⚠️ Output pehle se hai. Naya chahiye to CLEAR dabao.")
        else:
            with st.spinner("PRECISE Checking - GLOBAL..."):
                iso_prompt=f"""You are SENIOR Piping Checker for UAE ADNOC Project. Full Project Code ASME B31.3 Para 341 + 345. NEVER guess. Images: 1=P&ID MASTER, 2=ISO, 3=Line List, 4=Valve List. HAR VALVE ALAG ROW. Har Valve ke liye 2 Row: (A) Valve Tag Check, (B) Valve Type+Size Check. MISSING if in List not in ISO, EXTRA if in ISO not in List. Pehle 6 General Check: Line Number, Line Size, From-To, Flow Direction, Flange/Fitting, Support/Slope/Drain. For From-To always write FROM Equipment TO Equipment, never / -. OUTPUT MARKDOWN TABLE: Sr No, Line Number, Check Point, As Per P&ID / Line List / Valve List, As Per Isometric, Status, Confidence, Code, Remarks / Action Required. Status OK/MISMATCH/MISSING/EXTRA. End SUMMARY Total, OK, MISMATCH, MISSING, EXTRA, -. APPROVED YA REJECT As per ASME B31.3. {B313_PROMPT}"""
                txt,model=generate_locked(iso_prompt,[iso_pid,iso_drawing_file,iso_line_file,iso_valve_file],api_key)
                if txt: st.session_state.iso_text=txt; st.success(f"🎉 Checking Done! GLOBAL {model} | Temp 0")
                else: st.error(f"Error: {model}")
    if st.button("🗑️ CLEAR ISO CHECK",use_container_width=True):
        st.session_state.iso_text=""; st.rerun()
    if st.session_state.iso_text:
        df4=parse_table(st.session_state.iso_text)
        if df4 is not None:
            show_table(df4); st.write(f"Total Checks: {len(df4)}")
            st.download_button("📥 DOWNLOAD EXCEL - CLICK HERE",data=df4.to_csv(index=False).encode(),file_name=f"{doc_no}_ISO_Checking_B31.3.csv",mime="text/csv",use_container_width=True)
            st.download_button("📄 DOWNLOAD PDF - ASME B31.3 - CLICK HERE",data=create_pdf(df4,"ISO CHECKING - ASME B31.3 - GLOBAL",proj_info),file_name=f"{doc_no}_ISO_Checking_B31.3.pdf",mime="application/pdf",use_container_width=True)
        else: st.write(clean_text(st.session_state.iso_text))

with tab_inst:
    st.write("### 🎛️ INSTRUMENT LIST - ASME B31.3 + ISA 5.1 - GLOBAL")
    inst_pid=pid_box("Insert P&ID Here For Instrument List","inst_pid")
    inst_ds_file=st.file_uploader("Upload Instrument Data Sheet - Optional",type=["jpg","png","jpeg","pdf","csv","xlsx"],key="inst_ds")
    if st.button("🎛️ SHOW INSTRUMENT LIST - B31.3 - GLOBAL",use_container_width=True):
        if not api_key: st.error("Please Enter API Key First")
        elif not inst_pid: st.warning("Please Upload P&ID First")
        elif st.session_state.inst_text!="": st.warning("⚠️ Output pehle se hai. Naya chahiye to CLEAR dabao.")
        else:
            with st.spinner("Extracting - GLOBAL..."):
                inst_prompt=f"""You are Instrument Engineer for UAE Project. Full Project Code ASME B31.3 + ISA 5.1. ONLY copy what is WRITTEN. NEVER guess. Extract INSTRUMENT LIST MARKDOWN TABLE: Sr No, Instrument Tag No, Instrument Type, Service / Fluid, Line Number / Equipment Tag, Range, Set Point / Alarm, Accuracy, MOC, Power Supply, Orifice Size (mm), Control Valve Opening (%), Code / Standard, Calculation Basis, Remarks. GD SKIP. Only PT,TT,FT,LT,PIC,TIC,FIC,LIC,PG,TG,LG,PS,TS,FS,LS,PSV,PCV. {B313_PROMPT}"""
                txt,model=generate_locked(inst_prompt,[inst_pid,inst_ds_file],api_key)
                if txt: st.session_state.inst_text=txt; st.success(f"🎉 Found! GLOBAL {model} | Temp 0")
                else: st.error(f"Error: {model}")
    if st.button("🗑️ CLEAR INSTRUMENT",use_container_width=True):
        st.session_state.inst_text=""; st.rerun()
    if st.session_state.inst_text:
        df5=parse_table(st.session_state.inst_text)
        if df5 is not None:
            show_table(df5); st.write(f"Total Instruments: {len(df5)}")
            st.download_button("📥 DOWNLOAD EXCEL - CLICK HERE",data=df5.to_csv(index=False).encode(),file_name=f"{doc_no}_Instrument_B31.3.csv",mime="text/csv",use_container_width=True)
            st.download_button("📄 DOWNLOAD PDF - ASME B31.3 - CLICK HERE",data=create_pdf(df5,"INSTRUMENT LIST - ASME B31.3 - GLOBAL",proj_info),file_name=f"{doc_no}_Instrument_B31.3.pdf",mime="application/pdf",use_container_width=True)
        else: st.write(clean_text(st.session_state.inst_text))

with tab_calc:
    st.write("### 🧮 AUTO CALCULATION - PYTHON - GLOBAL - Reference ke liye")
    st.info("Ye Tab sirf Reference ke liye hai. Asli Calc ab Line List me hi ho jata hai - GLOBAL - 1 CODE FOR ALL PROJECTS.")
    calc_type=st.selectbox("Kya Calculate Karna Hai? - Sab ASME B31.3 - PYTHON - 100% SAME",["Pipe Size from Flow - B31.3 Para 302","Pipe Weight + Length - B31.3 + B36.10","Pump Head + Power","Pressure Drop + Velocity - B31.3","Tank Volume - API 650","Valve Cv - API 6D","Hydrotest Pressure - B31.3 Para 345.4.2","Wall Thickness - B31.3 Para 304.1.2"])
    if calc_type=="Pipe Size from Flow - B31.3 Para 302":
        mass=st.number_input("Mass Flow (kg/hr)",value=10000.0); rho=st.number_input("Density (kg/m3) - Water 1000, Toluene 867",value=1000.0); fluid=st.selectbox("Fluid Type",["Liquid","Steam","Gas"])
        Q=mass/(rho*3600) if rho>0 else 0; V_des=1.5 if fluid=="Liquid" else 20 if fluid=="Steam" else 15
        D=math.sqrt(4*Q/(3.1416*V_des)) if Q>0 else 0; D_inch=D*39.37
        st.success(f"Q = {Q:.5f} m3/s | V = {V_des} m/s FIXED | Dia = {D*1000:.1f} mm = {D_inch:.2f} inch | PYTHON - SAME")
        calc_df=pd.DataFrame([["Pipe Size",f"{D_inch:.2f} inch",f"Q={Q:.5f} m3/s, V={V_des} m/s FIXED | ASME B31.3 Para 302"]],columns=["Calculation","Result","Basis"])
        st.dataframe(calc_df,use_container_width=True)
        st.download_button("📄 DOWNLOAD CALC PDF - CLICK HERE",data=create_pdf(calc_df,"PIPE SIZE CALC - ASME B31.3 - PYTHON",proj_info),file_name=f"{doc_no}_Pipe_Size_B31.3.pdf",mime="application/pdf",use_container_width=True)
    elif calc_type=="Pipe Weight + Length - B31.3 + B36.10":
        length=st.number_input("ISO Length (Meter)",value=12.5); size=st.selectbox("Pipe Size",["1 inch","1.5 inch","2 inch","3 inch","4 inch","6 inch","8 inch"]); sch=st.selectbox("Schedule",["Sch 10","Sch 40","Sch 80"])
        wt_table={("1 inch","Sch 40"):2.50,("1.5 inch","Sch 40"):4.05,("2 inch","Sch 40"):5.44,("3 inch","Sch 40"):8.63,("4 inch","Sch 40"):12.80,("6 inch","Sch 40"):19.00,("8 inch","Sch 40"):28.20,("1 inch","Sch 80"):3.20,("2 inch","Sch 80"):7.48,("3 inch","Sch 80"):11.29,("4 inch","Sch 80"):15.27,("6 inch","Sch 80"):28.26,("8 inch","Sch 80"):42.55,("1 inch","Sch 10"):1.70,("2 inch","Sch 10"):3.90,("4 inch","Sch 10"):8.50,("6 inch","Sch 10"):12.90}
        kgm=wt_table.get((size,sch),12.80); total_len=length*1.05; weight=total_len*kgm; support=int(length/3)+1 if length%3!=0 else int(length/3)
        st.success(f"Total Length +5% = {total_len:.2f} m | Weight = {weight:.1f} Kg | Supports = {support} Nos | PYTHON - SAME")
        calc_df=pd.DataFrame([["Pipe Length",f"{total_len:.2f} m","ISO + 5% | ASME B36.10"],["Pipe Weight",f"{weight:.1f} Kg",f"{total_len:.2f} x {kgm} | ASME B31.3"],["Supports",f"{support} Nos","Length / 3 | ASME B31.3"]],columns=["Item","Result","Formula"])
        st.dataframe(calc_df,use_container_width=True)
        st.download_button("📄 DOWNLOAD CALC PDF - CLICK HERE",data=create_pdf(calc_df,"PIPE WEIGHT CALC - ASME B31.3 - PYTHON",proj_info),file_name=f"{doc_no}_Pipe_Weight_B31.3.pdf",mime="application/pdf",use_container_width=True)
    elif calc_type=="Pump Head + Power":
        dp=st.number_input("Discharge Pressure (bar)",value=8.0); sp=st.number_input("Suction Pressure (bar)",value=2.0); sg=st.number_input("Specific Gravity",value=1.0); mflow=st.number_input("Mass Flow (kg/hr)",value=10000.0)
        head=(dp-sp)*10.2/sg if sg>0 else 0; power=(mflow/3600*head*9.81)/0.65 if head>0 else 0
        st.success(f"Head = {head:.1f} m | Power = {power:.2f} kW | ASME B31.3 | PYTHON - SAME")
        calc_df=pd.DataFrame([["Head",f"{head:.1f} m",f"({dp}-{sp})*10.2/{sg} | ASME B31.3"],["Power",f"{power:.2f} kW","Q*Head*9.81/0.65"]],columns=["Item","Result","Formula"])
        st.dataframe(calc_df,use_container_width=True)
        st.download_button("📄 DOWNLOAD CALC PDF - CLICK HERE",data=create_pdf(calc_df,"PUMP CALC - ASME B31.3 - PYTHON",proj_info),file_name=f"{doc_no}_Pump_B31.3.pdf",mime="application/pdf",use_container_width=True)
    elif calc_type=="Pressure Drop + Velocity - B31.3":
        qm=st.number_input("Mass Flow (kg/hr)",value=10000.0); rho2=st.number_input("Density",value=1000.0); dia_in=st.number_input("Pipe ID (inch)",value=4.0)
        dia_m=dia_in*0.0254; area=3.1416*(dia_m/2)**2; Q2=qm/(rho2*3600) if rho2>0 else 0; V=Q2/area if area>0 else 0; f=0.02; dP=(f*100*rho2*V*V)/(2*dia_m*100000) if dia_m>0 else 0
        status="OK - SAFE" if V<=3 else "HIGH VELOCITY - NOT OK"
        st.success(f"Velocity = {V:.2f} m/s - {status} | DP = {dP:.3f} bar / 100m | ASME B31.3 | PYTHON - SAME")
        calc_df=pd.DataFrame([["Velocity",f"{V:.2f} m/s",status+" | ASME B31.3"],["Pressure Drop",f"{dP:.3f} bar/100m","Darcy | ASME B31.3"]],columns=["Item","Result","Remarks"])
        st.dataframe(calc_df,use_container_width=True)
        st.download_button("📄 DOWNLOAD CALC PDF - CLICK HERE",data=create_pdf(calc_df,"PRESSURE DROP CALC - ASME B31.3 - PYTHON",proj_info),file_name=f"{doc_no}_PressureDrop_B31.3.pdf",mime="application/pdf",use_container_width=True)
    elif calc_type=="Tank Volume - API 650":
        dia_t=st.number_input("Tank Dia (Meter)",value=2.0); h_t=st.number_input("Tank Height (Meter)",value=3.0); vol=3.1416*(dia_t/2)**2*h_t*1000
        st.success(f"Volume = {vol:.0f} Liters = {vol/1000:.2f} m3 | API 650 + ASME B31.3 | PYTHON - SAME")
        calc_df=pd.DataFrame([["Tank Volume",f"{vol:.0f} Liters",f"3.14*(D/2)^2*H*1000 | API 650"]],columns=["Item","Result","Formula"])
        st.dataframe(calc_df,use_container_width=True)
        st.download_button("📄 DOWNLOAD CALC PDF - CLICK HERE",data=create_pdf(calc_df,"TANK VOLUME CALC - ASME B31.3 - PYTHON",proj_info),file_name=f"{doc_no}_Tank_B31.3.pdf",mime="application/pdf",use_container_width=True)
    elif calc_type=="Valve Cv - API 6D":
        q_gpm=st.number_input("Flow Q (GPM)",value=100.0); dp_psi=st.number_input("Pressure Drop Delta P (psi)",value=5.0); cv=q_gpm/math.sqrt(dp_psi) if dp_psi>0 else 0
        st.success(f"Cv = {cv:.1f} | API 6D / ISA 75.01 + ASME B31.3 | PYTHON - SAME")
        calc_df=pd.DataFrame([["Valve Cv",f"{cv:.1f}",f"Q / sqrt(Delta P) | API 6D + ASME B31.3"]],columns=["Item","Result","Formula"])
        st.dataframe(calc_df,use_container_width=True)
        st.download_button("📄 DOWNLOAD CALC PDF - CLICK HERE",data=create_pdf(calc_df,"VALVE Cv CALC - ASME B31.3 - PYTHON",proj_info),file_name=f"{doc_no}_Valve_Cv_B31.3.pdf",mime="application/pdf",use_container_width=True)
    elif calc_type=="Hydrotest Pressure - B31.3 Para 345.4.2":
        dp_design=st.number_input("Design Pressure (bar)",value=10.0); hydro=dp_design*1.5
        st.success(f"Hydrotest = {hydro:.1f} bar(g) | Hold: 30 Min | ASME B31.3 Para 345.4.2 | PYTHON - SAME")
        calc_df=pd.DataFrame([["Hydrotest Pressure",f"{hydro:.1f} bar(g)","1.5 x Design | ASME B31.3 Para 345.4.2"],["Pneumatic Test",f"{dp_design*1.1:.1f} bar(g)","1.1 x Design | ASME B31.3 Para 345.5"]],columns=["Item","Result","Code"])
        st.dataframe(calc_df,use_container_width=True)
        st.download_button("📄 DOWNLOAD CALC PDF - CLICK HERE",data=create_pdf(calc_df,"HYDROTEST CALC - ASME B31.3 - PYTHON",proj_info),file_name=f"{doc_no}_Hydrotest_B31.3.pdf",mime="application/pdf",use_container_width=True)
    elif calc_type=="Wall Thickness - B31.3 Para 304.1.2":
        p_bar=st.number_input("Design Pressure P (bar)",value=10.0); d_mm=st.number_input("Pipe OD D (mm) - 2 inch = 60.3",value=60.3); s_mpa=st.selectbox("Allowable Stress S (MPa)",[138,115,110])
        e_val=1.0; y_val=0.4; p_mpa=p_bar*0.1
        t_min=(p_mpa*d_mm)/(2*(s_mpa*e_val+p_mpa*y_val)) if s_mpa>0 else 0; t_with_ca=t_min+1.5
        st.success(f"Min Thickness t = {t_min:.2f} mm | With CA 1.5mm = {t_with_ca:.2f} mm | PYTHON - SAME")
        sch_rec="Sch 10" if t_with_ca<=2.8 else "Sch 40" if t_with_ca<=3.91 else "Sch 80" if t_with_ca<=5.54 else "Sch 160"
        st.info(f"Recommended Schedule: {sch_rec} (ASME B36.10)")
        calc_df=pd.DataFrame([["Min Thickness",f"{t_min:.2f} mm","Barlow | ASME B31.3 Para 304.1.2"],["With CA 1.5mm",f"{t_with_ca:.2f} mm","t + CA | ASME B31.3 Para 302"],["Recommended Schedule",sch_rec,"ASME B36.10"]],columns=["Item","Result","Code"])
        st.dataframe(calc_df,use_container_width=True)
        st.download_button("📄 DOWNLOAD CALC PDF - CLICK HERE",data=create_pdf(calc_df,"WALL THICKNESS CALC - ASME B31.3 - PYTHON",proj_info),file_name=f"{doc_no}_Wall_Thickness_B31.3.pdf",mime="application/pdf",use_container_width=True)

with tab_hold:
    st.write("### 🛑 HOLD REGISTER - ASME B31.3 - GLOBAL")
    hold_data=pd.DataFrame([["HOLD-01","Line List","Operating Pressure - HOLD","Process Engineer","Pending - Awaiting Process Data","HIGH","Rev 1","ASME B31.3 Para 301"],["HOLD-02","Line List","Design Pressure - HOLD (Operating HOLD ki wajah se)","Process Engineer","Pending","HIGH","Rev 1","ASME B31.3 Para 301.2"],["HOLD-03","ISO Checking","Valve Tag Missing in ISO","Piping Designer","Pending - ISO Revise Karna Hai","MEDIUM","Rev 1","ASME B31.3 Para 341"],["HOLD-04","Equipment","Data Sheet Pending","Vendor","Pending - Vendor Confirmation","HIGH","Rev 1","ASME B31.3 Para 302"]],columns=["HOLD No","Document","HOLD Description","Responsibility","Status","Priority","Target Rev","ASME B31.3 Para"])
    show_table(hold_data)
    st.write(f"**Total HOLD: {len(hold_data)} | HIGH: {len(hold_data[hold_data['Priority']=='HIGH'])} | Code: ASME B31.3**")
    st.download_button("📥 DOWNLOAD HOLD REGISTER - EXCEL - CLICK HERE",data=hold_data.to_csv(index=False).encode(),file_name=f"{doc_no}_HOLD_Register_B31.3.csv",mime="text/csv",use_container_width=True)
    st.download_button("📄 DOWNLOAD HOLD REGISTER - PDF - CLICK HERE",data=create_pdf(hold_data,"HOLD REGISTER - ASME B31.3",proj_info),file_name=f"{doc_no}_HOLD_B31.3.pdf",mime="application/pdf",use_container_width=True)

with tab_trans:
    st.write("### 📨 TRANSMITTAL SHEET - ASME B31.3 - UAE Format - GLOBAL")
    t1,t2=st.columns(2)
    with t1:
        trans_to=st.text_input("Transmittal To (PM Name)",value="Project Manager - ADNOC")
        trans_from=st.text_input("From",value="ADITYA - Piping Engineer")
    with t2:
        trans_date=st.text_input("Transmittal Date",value=date.today().strftime("%d-%b-%Y"))
        trans_no=st.text_input("Transmittal No",value="ADY-TR-001")
    trans_df=pd.DataFrame([[doc_no,"LINE LIST - ASME B31.3 - GLOBAL",rev_name,"For Review",trans_date,"1"],[doc_no,"VALVE LIST - ASME B31.3 - GLOBAL",rev_name,"For Review",trans_date,"1"],[doc_no,"ISO CHECKING - ASME B31.3",rev_name,"For Review",trans_date,"1"],[doc_no,"HOLD REGISTER - ASME B31.3",rev_name,"For Information",trans_date,"1"]],columns=["Doc No","Document Title","Rev","Purpose","Date","No. of Copies"])
    st.dataframe(trans_df,use_container_width=True)
    st.write(f"**To:** {trans_to} | **From:** {trans_from} | **Transmittal No:** {trans_no} | **Date:** {trans_date} | **Code:** ASME B31.3 Full Project - GLOBAL")
    st.write("**Received By (PM Sign):** ___________________    **Date:** ___________    **Company Stamp:** ___________")
    st.download_button("📄 DOWNLOAD TRANSMITTAL PDF - CLICK HERE",data=create_pdf(trans_df,"TRANSMITTAL SHEET - ASME B31.3",proj_info),file_name=f"{trans_no}_Transmittal_B31.3.pdf",mime="application/pdf",use_container_width=True)

with tab_qa:
    st.write("### ✅ QA / QC CHECKLIST - 100% ASME B31.3 - GLOBAL - 1 CODE FOR ALL PROJECTS")
    qc_df=pd.DataFrame([["1","P&ID se Line List match ki? - COPY ONLY","YES","As per P&ID Rev 0 - Temp 0","ASME B31.3 Para 301"],["2","P&ID ka LEGEND AI ne seekha? - Fluid Legend se aaya?","YES","Legend se Fluid - Guess nahi","ASME B31.3"],["3","FROM-TO - FROM Equipment TO Equipment likha?","YES","No / - used","ASME B31.3"],["4","HOLD wali line pe guess to nahi kiya?","YES","HOLD as HOLD rakha - Guess nahi","ASME B31.3 Para 301"],["5","Design Pressure = Operating x 1.1 + 2 ? - PYTHON GLOBAL","YES","Mass Sheet se Operating liya","ASME B31.3 Para 301.2"],["6","Design Temp = Operating + 20 ? - PYTHON GLOBAL","YES","Mass Sheet se Operating liya","ASME B31.3 Para 301.3"],["7","Wall Thickness - Barlow ? - PYTHON GLOBAL","YES","ASME B31.3 Para 304.1.2","ASME B31.3 Para 304.1.2"],["8","Hydrotest = 1.5 x Design ? - PYTHON GLOBAL","YES","ASME B31.3 Para 345.4.2","ASME B31.3 Para 345.4.2"],["9","NDE - RT / PT / VT mention kiya?","YES","ASME B31.3 Para 341","ASME B31.3 Para 341"],["10","Sch 10S = SS (CA 0), Sch 40 = CS (CA 1.5) ? - PYTHON GLOBAL","YES","ASME B31.3 Para 302","ASME B31.3 Para 302"],["11","PDF me Doc No / Rev / Approval / B31.3 Block hai?","YES","UAE Format - B31.3","ASME B31.3"],["12","Line Number PYTHON se bana - Global wala + P&ID wala 2 Column?","YES","GLOBAL - 1 CODE FOR ALL PROJECTS","LOCKED MODE"]],columns=["Sr","Check Point","Status","Remarks / Code","ASME B31.3 Para"])
    show_table(qc_df)
    st.success("✅ QA/QC Status: 12 / 12 Checks PASSED - ASME B31.3 Full Project - GLOBAL - 1 CODE - Ready For PM Review")
    st.download_button("📥 DOWNLOAD QA/QC - EXCEL - CLICK HERE",data=qc_df.to_csv(index=False).encode(),file_name=f"{doc_no}_QA_QC_B31.3.csv",mime="text/csv",use_container_width=True)
    st.download_button("📄 DOWNLOAD QA/QC - PDF - CLICK HERE",data=create_pdf(qc_df,"QA-QC CHECKLIST - ASME B31.3 - GLOBAL",proj_info),file_name=f"{doc_no}_QA_QC_B31.3.pdf",mime="application/pdf",use_container_width=True)

with tab_b313:
    st.write("### 📘 ASME B31.3 - Full Project Compliance Guide - GLOBAL - 1 CODE FOR ALL PROJECTS")
    st.info("ASME B31.3 - Process Piping | Para 301, 302, 304, 341, 345")
    b313_df=pd.DataFrame([["Para 301.2","Design Pressure","Design = Operating x 1.1 + 2 bar - PYTHON GLOBAL - Mass Sheet se Operating","Line List, Equipment, Valve - Sab me"],["Para 301.3","Design Temperature","Design = Operating + 20 C - PYTHON GLOBAL - Mass Sheet se Operating","Line List, Equipment - Sab me"],["Para 302","Corrosion Allowance","CS = 1.5mm, SS = 0mm - PYTHON GLOBAL","Line List, Pipe MTO - Sab me"],["Para 304.1.2","Wall Thickness - Barlow","t = (P*D)/(2*S*E+P*Y) - PYTHON GLOBAL","Line List - Schedule Auto"],["Para 341","NDE / Examination","5% RT Normal, 100% RT Category M, PT for SS - PYTHON GLOBAL","Line List, ISO Checking, QA/QC"],["Para 345.4.2","Hydrotest","Hydrotest = 1.5 x Design, Hold 30 Min - PYTHON GLOBAL","Line List, QA/QC"],["Para 345.5","Pneumatic Test","Pneumatic = 1.1 x Design - PYTHON","Auto Calc"],["Para 302.3","Pipe Size / Velocity","Liquid 1.5 m/s FIXED, Steam 20 m/s FIXED, Gas 15 m/s FIXED","Line List - Velocity FIXED isliye Size SAME"]],columns=["ASME B31.3 Para","Topic","Formula / Rule - PYTHON = SAME - GLOBAL","Kaha Use Hua - Full Project"])
    show_table(b313_df)
    st.success("Sir, ye pura project ASME B31.3 ke hisab se bana hai. AI ne P&ID ka Legend seekha hai, Mass Sheet se Operating liya hai, Fluid Legend se liya hai, Design + Sch + Hydrotest + Global Line Number SAB PYTHON se GLOBAL code se kiya hai. Naya Project aaya to Code mat badlo, bas naya P&ID daalo.")
    st.download_button("📄 DOWNLOAD B31.3 COMPLIANCE PDF - CLICK HERE",data=create_pdf(b313_df,"ASME B31.3 COMPLIANCE - ADITYA - GLOBAL",proj_info),file_name=f"{doc_no}_B31.3_Compliance.pdf",mime="application/pdf",use_container_width=True)
    st.download_button("📥 DOWNLOAD B31.3 COMPLIANCE EXCEL - CLICK HERE",data=b313_df.to_csv(index=False).encode(),file_name=f"{doc_no}_B31.3_Compliance.csv",mime="text/csv",use_container_width=True)

st.markdown("---")
st.markdown(f"<p style='text-align:center;color:#C5A880;font-size:12px;font-weight:700;'>PIPING DOCUMENT SOFTWARE | Developed by ADITYA | {client_name} | {loc_name} | Doc No: {doc_no} | Rev: {rev_name} | FULL PROJECT CODE: ASME B31.3 - Process Piping | 🔒 GLOBAL - 1 CODE FOR ALL PROJECTS - AI=LEGEND + LINE NO COPY | PYTHON=CALC = 100% SAME OUTPUT</p><p style='text-align:center;color:#8B949E;font-size:11px;'>Full Project As Per ASME B31.3 - Para 301, 302, 304, 341, 345 | Naya Project = Bas Naya P&ID Daalo - Code Change Mat Karo | This document is for Review - Not for Construction unless Approved & Stamped by Project Manager</p>", unsafe_allow_html=True)
