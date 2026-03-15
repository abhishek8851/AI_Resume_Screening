import spacy, re
from pymongo import MongoClient
from sentence_transformers import SentenceTransformer, util

nlp = spacy.load("en_core_web_sm")
embed_model = SentenceTransformer("all-MiniLM-L6-v2")

def extract_personal_info(text):
    # print("NLPPPPPPP")
    doc = nlp(text)

    name = None
    location = None

    for ent in doc.ents:

        if ent.label_ == "PERSON" and name is None:
            name = ent.text

        # if ent.label_ == "GPE":
        #     location = ent.text

    email = re.findall(r'\S+@\S+', text)

    phone = re.findall(r'\b\d{10}\b', text)

    return {
        "name": name,
        "email": email[0] if email else None,
        "phone": phone[0] if phone else None,
        # "location": location
    }

def extract_skills(text, skill_list):

    found_skills = []

    for skill in skill_list:
        if skill.lower() in text.lower():
            found_skills.append(skill)

    return list(set(found_skills))

def semantic_skill_extraction(text, skills):

    sentences = text.split("\n")

    sentence_embeddings = embed_model.encode(sentences)
    skill_embeddings = embed_model.encode(skills)

    matched_skills = set()

    for i, sent_emb in enumerate(sentence_embeddings):

        similarities = util.cos_sim(sent_emb, skill_embeddings)

        for idx, score in enumerate(similarities[0]):

            if score > 0.6:
                matched_skills.add(skills[idx])

    return list(matched_skills)

def extract_experience(text):

    pattern = r'([A-Z][A-Za-z ]+)\s*(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)?.*?\d{4}\s*-\s*(Present|\w+\s\d{4})'

    matches = re.findall(pattern, text)

    experience_list = []

    for match in matches:
        experience_list.append(match[0])

    return experience_list