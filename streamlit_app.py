import streamlit as st
import requests, base64

st.set_page_config(page_title="PID Software", layout="wide")
st.title("PID SOFTWARE - Aditya")

api_key = st.secrets.get("GEMINI_API_KEY", "")

st.write("### STEP 1: P&ID Photo / PDF daalo")
pid_file = st.file_uploader("P&ID daalo", type=["jpg","png","jpeg","pdf"], key="pid")

st.write("### STEP 2: Process Data Sheet hai to daalo (Optional hai)")
datasheet_file = st.file_uploader("Process Data Sheet daalo - hai to hi daalo", type=["jpg","png","jpeg","pdf","csv","xlsx"], key="ds")

if datasheet_file:
    st.success("✅ Data Sheet mil gayi - Pressure / Temp isi se lunga")
else:
    st.info("ℹ️ Data Sheet nahi di hai - to bas Line List dunga, Pressure me '-' likhunga")

if st.button("Generate"):
    if not pid_file:
        st.warning("Pehle P&ID daalo bro!")
    else:
        with st.spinner("Bana raha hu..."):
            if datasheet_file:
                prompt = """Pehli file P&ID hai, dusri file Process Data Sheet hai.
                P&ID se saari Line List nikalo - 15 column me: Line Number, Fluid / Service, Line Size (NPS), Piping Material Class, From-To Equipment, Design Pressure, Design Temperature, Operating Pressure, Operating Temperature, Corrosion Allowance, Insulation Type and Thickness, Heat Tracing, Hydrotest Pressure, NDE Requirements, Pipe Schedule, Remarks.
                Design / Operating Pressure aur Temperature SIRF Process Data Sheet se lo, apne man se mat likho.
                """
            else:
                prompt = """Is P&ID se poori Line List nikalo - 15 column me: Line Number, Fluid / Service, Line Size (NPS), Piping Material Class, From-To Equipment, Design Pressure, Design Temperature, Operating Pressure, Operating Temperature, Corrosion Allowance, Insulation Type and Thickness, Heat Tracing, Hydrotest Pressure, NDE Requirements, Pipe Schedule, Remarks.
                IMPORTANT: Process Data Sheet nahi di gayi hai, isliye Design / Operating Pressure aur Temperature me '-' likho, apne man se number mat banao.
                """

            parts = [{"text": prompt}]
            for f in [pid_file, datasheet_file]:
                if f:
                    # PDF ke liye bhi image jaisa bhej rahe hai, Gemini padh lega
                    b64 = base64.b64encode(f.getvalue()).decode()
                    mime = f.type if f.type else "application/pdf"
                    parts.append({"inline_data": {"mime_type": mime, "data": b64}})

            done = False
            for model in ["gemini-2.5-flash", "gemini-3.8-flash"]:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
                r = requests.post(url, json={"contents": [{"parts": parts}]}, timeout=120)
                if r.status_code == 200:
                    st.success(f"Ho gaya! Model: {model}")
                    st.write(r.json()["candidates"][0]["content"]["parts"][0]["text"])
                    done = True
                    break
            if not done:
                st.error("Gemini busy hai, 2 min baad phir Generate daba de")
