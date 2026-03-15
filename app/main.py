from fastapi import FastAPI, UploadFile, File
import tempfile
import os
import pdfplumber
import fitz
from app.ExtractResume import extract_personal_info , semantic_skill_extraction, extract_skills , extract_experience
import httpx
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()

tech_keywords = ["Machine Learning","Deep Learning","NLP","Computer Vision","LLMs",
"Generative AI","Transformers","LangChain","TensorFlow","Keras",
"Hugging Face","Streamlit","CrewAI","DSPy","PySpark","Docker",
"Git","HubSpot CRM","n8n","Ollama","LiveKit"]

db_keywords = ["mysql","postgresql","mongodb","redis","qdrant","weaviate","pinecone","faiss","MySQL","PostgreSQL","MongoDB","Redis","SQLite","Chroma DB","SQL"]


client = MongoClient("mongodb://localhost:27017/")
db = client["resume_db"]
collection = db["parsed_resumes"]

app = FastAPI()

@app.post("/upload_cv")
async def upload_resume(file: UploadFile = File(...)):
    
    if not file.filename.lower().endswith(".pdf"):
        return {"error": "Only PDF files are allowed"}

    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        tmp.write(await file.read())
        pdf_path = tmp.name

    # try:
        data = await extract_pdf_text(pdf_path)
        print(data)
        personal_info = extract_personal_info(data)
        techStack = extract_skills(data, tech_keywords)
        db_names = extract_skills(data, db_keywords)
        semantic_skills = semantic_skill_extraction(data, tech_keywords)
        experience = extract_experience(data)
        result = {
        "personal_info": personal_info,
        "techStack": list(set(techStack + semantic_skills)),
        "db_names": db_names,
        "experience": experience
    }
        inserted = collection.insert_one(result)
        result["_id"] = str(inserted.inserted_id)
    return result


async def extract_pdf_text(path):
    text = ""

    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            t = page.extract_text()
            if t:
                text += t + "\n"

    return text

@app.get("/testing")
async def forTest(data: dict):
    print(data)
    return "TESTING DONE AGAIN"