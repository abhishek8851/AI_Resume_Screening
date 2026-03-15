import streamlit as st
import requests

st.title("AI Resume Screening System")

st.write("Upload a resume (PDF) to extract information")

uploaded_file = st.file_uploader("Upload Resume", type=["pdf"])

if uploaded_file is not None:

    st.success("File uploaded successfully")

    if st.button("Analyze Resume"):

        files = {"file": (uploaded_file.name, uploaded_file, "application/pdf")}

        response = requests.post(
            # "http://127.0.0.1:8080/upload_cv",   #on local url
            "http://api:8000/upload_cv"
            files=files
        )

        if response.status_code == 200:

            data = response.json()

            st.subheader("Extracted Resume Data")

            st.write("### Personal Info")
            st.json(data["personal_info"])

            st.write("### Tech Stack")
            st.write(data["techStack"])

            st.write("### Databases")
            st.write(data["db_names"])

            st.write("### Experience")
            st.write(data["experience"])

        else:
            st.error("Error processing resume")