import streamlit as st
import pandas as pd

st.set_page_config(page_title="ADITYA SOFTWARE", layout="wide")
st.markdown("<h1 style='text-align:center; color:#38BDF8;'>ADITYA SOFTWARE</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align:center; color:white;'>PDF / IMAGE ➔ LINE LIST | PROCESS DATA SHEET ➔ TEMP / PRESSURE</p>", unsafe_allow_html=True)

if "data" not in st.session_state:
    st.session_state.data = []
if "show_pds" not in st.session_state:
    st.session_state.show_pds = False

# --- OPTION 1 : PDF / IMAGE SE LINE LIST ---
st.markdown("### OPTION 1 : PDF / IMAGE DALO - LINE LIST BAN JAYEGI")
uploaded = st.file_uploader("P&ID / Line List ka PDF ya Image daalo", type=["pdf","png","jpg","jpeg"])

if uploaded:
    st.success(f"{uploaded.name} mil gaya! Ab neeche Process Data Sheet wala button daba ke Temp-Pressure daalo.")
    st.image(uploaded, width=300) if uploaded.type.startswith("image") else st.info("PDF upload ho gaya")

# --- OPTION 2 : BUTTON ---
st.markdown("---")
col1, col2 = st.columns([1,1])
with col1:
    if st.button("📄 PROCESS DATA SHEET FOR TEMPERATURE / PRESSURE VALUE", use_container_width=True):
        st.session_state.show_pds = True
with col2:
    if st.button("➕ DIRECT LINE LIST ADD KARO", use_container_width=True):
        st.session_state.show_pds = False

# --- PROCESS DATA SHEET FORM - Button dabane ke baad hi khulega ---
if st.session_state.show_pds:
    st.markdown("### PROCESS DATA SHEET - TEMP / PRESSURE VALUE")
    c1,c2,c3,c4 = st.columns(4)
    with c1:
        fluid = st.selectbox("Fluid / Service", ["Process Water","Steam","Hydrocarbon","Natural Gas","Chemical","Air","Other"], key="p_fluid")
        line_size = st.selectbox("Line Size (NPS)", ['1/2"','3/4"','1"','1.5"','2"','3"','4"','6"','8"','10"','12"'], key="p_size")
    with c2:
        d_press = st.text_input("Design Pressure", placeholder="10 bar", key="p_dp")
        o_press = st.text_input("Operating Pressure", placeholder="7 bar", key="p_op")
    with c3:
        d_temp = st.text_input("Design Temperature", placeholder="200 °C", key="p_dt")
        o_temp = st.text_input("Operating Temperature", placeholder="150 °C", key="p_ot")
    with c4:
        mat_class = st.selectbox("Piping Material Class", ["CS - Carbon Steel","SS304","SS316","CS + Lining"], key="p_mat")
        schedule = st.selectbox("Pipe Schedule", ["Sch 40","Sch 80","Sch 160","STD","XS"], key="p_sch")

    c5,c6,c7,c8 = st.columns(4)
    with c5:
        from_eq = st.text_input("From Equipment", placeholder="P-101A", key="p_from")
    with c6:
        to_eq = st.text_input("To Equipment", placeholder="V-102", key="p_to")
    with c7:
        corr = st.text_input("Corrosion Allowance", placeholder="3 mm", key="p_corr")
        hydro = st.text_input("Hydrotest Pressure", placeholder="15 bar", key="p_hydro")
    with c8:
        insul = st.selectbox("Insulation Type", ["Hot Insulation","Cold Insulation","No Insulation"], key="p_ins")
        thick = st.text_input("Thickness", placeholder="50 mm", key="p_thick")
        tracing = st.selectbox("Heat Tracing", ["No","Electric","Steam"], key="p_trace")
        nde = st.selectbox("NDE Requirements", ["Visual Only","RT 10%","RT 100%","UT + MT"], key="p_nde")

    line_no = st.text_input("Line Number", placeholder='e.g. 2"-P-101-1502', key="p_line")
    remarks = st.text_input("Remarks", key="p_rem")

    if st.button("✅ PROCESS DATA SE LINE LIST ME ADD KARO"):
        if not line_no:
            st.warning("Line Number daal bro!")
        else:
            row = {
                "Line Number": line_no, "Fluid / Service": fluid, "Line Size (NPS)": line_size,
                "Piping Material Class / Specification": mat_class,
                "From–To Equipment": f"{from_eq} -> {to_eq}",
                "Design Pressure": d_press, "Design Temperature": d_temp,
                "Operating Pressure": o_press, "Operating Temperature": o_temp,
                "Corrosion Allowance": corr,
                "Insulation Type and Thickness": f"{insul} - {thick}",
                "Heat Tracing": tracing, "Hydrotest Pressure": hydro,
                "NDE Requirements": nde, "Pipe Schedule": schedule, "Remarks": remarks
            }
            st.session_state.data.append(row)
            st.success("Ho gaya! Process Data Sheet se Temp-Pressure ke saath add ho gaya!")

# --- FINAL TABLE ---
if st.session_state.data:
    st.markdown("### FINAL LINE LIST - ADITYA SOFTWARE")
    df = pd.DataFrame(st.session_state.data)
    st.dataframe(df, use_container_width=True)
    st.download_button("📥 DOWNLOAD EXCEL", df.to_csv(index=False).encode(), "Aditya_Software_Line_List.csv")
