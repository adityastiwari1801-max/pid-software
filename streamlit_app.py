import streamlit as st
import pandas as pd

st.title("P&ID Line List Software")
st.write("Apni Line List yaha banao")

if "data" not in st.session_state:
    st.session_state.data = []

col1, col2 = st.columns(2)
with col1:
    line_no = st.text_input("Line Number - jaise 2-P-101")
    service = st.text_input("Service")
    size = st.text_input("Size")
with col2:
    from_to = st.text_input("From - To")
    material = st.text_input("Material")
    pressure = st.text_input("Pressure / Temp")

if st.button("Add Line"):
    if line_no:
        st.session_state.data.append([line_no, from_to, service, size, material, pressure])
        st.success("Line Add Ho Gayi!")

if st.session_state.data:
    df = pd.DataFrame(st.session_state.data, columns=["Line No", "From-To", "Service", "Size", "Material", "Pressure/Temp"])
    st.dataframe(df, use_container_width=True)
    st.download_button("Excel Download Karo", df.to_csv(index=False).encode(), "line_list.csv")
    if st.button("Sab Clear Karo"):
        st.session_state.data = []
        st.rerun()
