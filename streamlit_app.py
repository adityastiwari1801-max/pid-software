import streamlit as st
import requests, base64, io, re
import pandas as pd
from PIL import Image

st.set_page_config(page_title="PID Software", layout="wide")
st.title("PID SOFTWARE - Aditya")

st.markdown("""
<style>
html, body, [class*="css"] { font-size: 20px !important; }
h1 { font-size: 48px !important; }
.stButton > button { font-size: 22px !important; height: 60px !important; }
</style>
""", unsafe_allow_html=True)

api_key = st.secrets.get("GEMINI_API_KEY", "")

st.write("### STEP 1: Upload P&ID")
pid_file = st.file_uploader("Upload P&ID Photo / PDF", type=["jpg","png","jpeg","pdf"], key="pid")

st.write("### STEP 2: Upload Process Data Sheet (Optional)")
datasheet_file = st.file_uploader("Upload Process Data Sheet - Optional", type=["jpg","png","jpeg","pdf","csv","xlsx"], key="ds")

if datasheet_file:
    st.success("Process Data Sheet Uploaded - Pressure and Temperature will be taken from Data Sheet")
else:
    st.info("No Data Sheet Uploaded - Line List will be generated, Pressure and Temperature will show as -")

def compress_image(file):
    try:
        img = Image.open(file)
        img.thumbnail((3000, 3000))
        buf = io.BytesIO()
        img.convert("RGB").save(buf, format="JPEG", quality=95)
        return base64.b64encode(buf.getvalue()).decode(), "image/jpeg"
    except:
        file.seek(0)
        return base64.b64encode(file.read()).decode(), file.type or "application/pdf"

def parse_table(text):
    # Gemini ke table ko DataFrame me badlo
    lines = [l.strip() for l in text.split("\n") if l.strip().startswith("|")]
    if len(lines) < 3:
        return None
    headers = [h.strip() for h in lines[0].strip("|").split("|")]
    rows = []
    for l in lines[2:]:
        if set(l.replace("|","").replace("-","").replace(":","").strip()) == set():
            continue
        vals = [v.strip() for v in l.strip("|").split("|")]
        if len(vals) == len(headers):
            rows.append(vals)
    if not rows:
        return None
    return pd.DataFrame(rows, columns=headers)

def to_excel(df):
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Line List")
    return buf.getvalue()

if "result_text" not in st.session_state:
    st.session_state.result_text = ""

if st.button("Generate"):
    if not pid_file:
        st.warning("Please upload P&ID first")
    else:
        with st.spinner("Generating... Please wait - Do not refresh"):
            if datasheet_file:
                prompt = """First file is P&ID, second file is Process Data Sheet.
                Extract complete Line List from P&ID in a MARKDOWN TABLE with 15 columns: Line Number, Fluid / Service, Line Size (NPS), Piping Material Class, From-To Equipment, Design Pressure, Design Temperature, Operating Pressure, Operating Temperature, Corrosion Allowance, Insulation Type and Thickness, Heat Tracing, Hydrotest Pressure, NDE Requirements, Pipe Schedule, Remarks.
                Take Design / Operating Pressure and Temperature ONLY from Process Data Sheet. Do not assume values.
                """
            else:
                prompt = """Extract complete Line List from this P&ID in a MARKDOWN TABLE with 15 columns: Line Number, Fluid / Service, Line Size (NPS), Piping Material Class, From-To Equipment, Design Pressure, Design Temperature, Operating Pressure, Operating Temperature, Corrosion Allowance, Insulation Type and Thickness, Heat Tracing, Hydrotest Pressure, NDE Requirements, Pipe Schedule, Remarks.
                IMPORTANT: No Process Data Sheet is provided, so write '-' in Design / Operating Pressure and Temperature. Do not assume any values.
                """
            parts = [{"text": prompt}]
            for f in [pid_file, datasheet_file]:
                if f:
                    b64, mime = compress_image(f)
                    parts.append({"inline_data": {"mime_type": mime, "data": b64}})

            done = False
            for model in ["gemini-2.5-flash", "gemini-3.8-flash"]:
                try:
                    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
                    r = requests.post(url, json={"contents": [{"parts": parts}]}, timeout=90)
                    if r.status_code == 200:
                        st.session_state.result_text = r.json()["candidates"][0]["content"]["parts"][0]["text"]
                        st.success(f"Completed! Model: {model}")
                        done = True
                        break
                    else:
                        st.warning(f"{model} busy, trying next...")
                except requests.exceptions.Timeout:
                    st.warning(f"{model} timed out, trying next...")
                except Exception as e:
                    st.warning(f"Error with {model}: {e}")
            if not done:
                st.error("Timeout - Photo is too large or Gemini is busy. Please try again after 2 minutes.")

# Result + Excel
if st.session_state.result_text:
    st.write("### RESULT - LINE LIST")
    df = parse_table(st.session_state.result_text)
    if df is not None:
        st.dataframe(df, use_container_width=True)
        st.write(f"Total Lines: {len(df)}")
        st.download_button("📥 DOWNLOAD EXCEL - LINE LIST", data=to_excel(df), file_name="Aditya_Line_List.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
        st.download_button("📥 DOWNLOAD CSV", data=df.to_csv(index=False).encode(), file_name="Aditya_Line_List.csv", mime="text/csv")
    else:
        st.write(st.session_state.result_text)
        st.info("Table format me nahi aaya, upar wala text copy karke Excel me daal sakte ho")
