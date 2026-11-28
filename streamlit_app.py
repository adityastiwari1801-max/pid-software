import streamlit as st
import requests, base64, io
from PIL import Image

st.set_page_config(page_title="PID Software", layout="wide")
st.title("PID SOFTWARE - Aditya")

# Bigger UI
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

if st.button("Generate"):
    if not pid_file:
        st.warning("Please upload P&ID first")
    else:
        with st.spinner("Generating... Please wait - Do not refresh"):
            if datasheet_file:
                prompt = """First file is P&ID, second file is Process Data Sheet.
                Extract complete Line List from P&ID in 15 columns: Line Number, Fluid / Service, Line Size (NPS), Piping Material Class, From-To Equipment, Design Pressure, Design Temperature, Operating Pressure, Operating Temperature, Corrosion Allowance, Insulation Type and Thickness, Heat Tracing, Hydrotest Pressure, NDE Requirements, Pipe Schedule, Remarks.
                Take Design / Operating Pressure and Temperature ONLY from Process Data Sheet. Do not assume values.
                """
            else:
                prompt = """Extract complete Line List from this P&ID in 15 columns: Line Number, Fluid / Service, Line Size (NPS), Piping Material Class, From-To Equipment, Design Pressure, Design Temperature, Operating Pressure, Operating Temperature, Corrosion Allowance, Insulation Type and Thickness, Heat Tracing, Hydrotest Pressure, NDE Requirements, Pipe Schedule, Remarks.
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
                        st.success(f"Completed! Model: {model}")
                        st.write(r.json()["candidates"][0]["content"]["parts"][0]["text"])
                        done = True
                        break
                    else:
                        st.warning(f"{model} busy, trying next...")
                except requests.exceptions.Timeout:
                    st.warning(f"{model} timed out, trying next...")
                except Exception as e:
                    st.warning(f"Error with {model}: {e}")
            if not done:
                st.error("Timeout - Photo is too large or Gemini is busy. Please upload a smaller / clearer photo and try again after 2 minutes.")
