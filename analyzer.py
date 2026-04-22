# analyzer.py

# 🔹 Imports
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import spacy
from collections import Counter
import re

# 🔹 Load NLP model
nlp = spacy.load("en_core_web_sm")

# 🔹 Static Skill Database (fallback)
SKILLS_DB = [
    "python", "java", "c++", "sql",
    "machine learning", "deep learning",
    "data analysis", "nlp",
    "react", "node.js", "tensorflow",
    "communication", "leadership"
]

# =========================================================
# 🚀 1. Extract Skills from JD (Optional / fallback)
# =========================================================
def extract_skills_from_jd(jd_text):
    
    jd_text = jd_text.lower()
    
    vectorizer = TfidfVectorizer(stop_words='english', max_features=30)
    X = vectorizer.fit_transform([jd_text])
    
    keywords = vectorizer.get_feature_names_out()
    
    doc = nlp(" ".join(keywords))
    
    skills = []
    
    for token in doc:
        if token.pos_ in ["NOUN", "PROPN"]:
            skills.append(token.text)
    
    return list(set(skills))


# =========================================================
# 🚀 2. Match Skills (FAST STRING MATCHING)
# =========================================================
def match_skills(resume_text, jd_skills):
    
    resume_text = resume_text.lower()
    
    matched = []
    missing = []
    
    for skill in jd_skills:
        if skill.lower() in resume_text:
            matched.append(skill)
        else:
            missing.append(skill)
    
    return matched, missing


# =========================================================
# 🚀 3. Resume ↔ JD Similarity (TF-IDF)
# =========================================================
def match_with_jd(resume_text, jd_text):
    
    documents = [resume_text, jd_text]
    
    tfidf = TfidfVectorizer()
    vectors = tfidf.fit_transform(documents)
    
    similarity = cosine_similarity(vectors[0:1], vectors[1:2])
    
    return int(similarity[0][0] * 100)


# =========================================================
# 🚀 4. Basic Resume Skill Extraction
# =========================================================
def extract_skills(text):
    
    doc = nlp(text.lower())
    
    extracted = set()
    
    for token in doc:
        if token.text in SKILLS_DB:
            extracted.add(token.text)
    
    return list(extracted)


def analyze_resume(text):
    
    found_skills = extract_skills(text)
    
    missing_skills = [skill for skill in SKILLS_DB if skill not in found_skills]
    
    score = int((len(found_skills) / len(SKILLS_DB)) * 100)
    
    return score, found_skills, missing_skills


# =========================================================
# 🚀 5. Final ATS Score
# =========================================================
def compute_ats_score(matched, jd_skills, similarity_score):
    
    if not jd_skills:
        return similarity_score
    
    skill_score = len(matched) / len(jd_skills)
    
    final_score = (0.6 * (similarity_score / 100)) + (0.4 * skill_score)
    
    return int(final_score * 100)


# =========================================================
# 🚀 6. AI Feedback Generator
# =========================================================
def generate_feedback(score, missing_skills, match_score):
    
    feedback = []
    
    if score < 50:
        feedback.append("Your resume lacks many important skills. Consider improving it.")
    elif score < 75:
        feedback.append("Your resume is decent but can be improved with more relevant skills.")
    else:
        feedback.append("Your resume is strong and well-aligned with industry requirements.")
    
    if missing_skills:
        feedback.append(f"Consider adding these skills: {', '.join(missing_skills[:5])}")
    
    if match_score < 50:
        feedback.append("Your resume does not match the job description well.")
    elif match_score < 75:
        feedback.append("Your resume partially matches the job description.")
    else:
        feedback.append("Great! Your resume closely matches the job description.")
    
    return feedback
def get_keyword_density(resume_text: str, jd_skills: list) -> dict:
    """
    Returns keyword frequency data for matched skills.
    Counts how many times each matched skill appears in the resume.
    """
    resume_text = resume_text.lower()
    density = {}

    for skill in jd_skills:
        skill_lower = skill.lower()
        # Count occurrences using word boundary matching
        count = len(re.findall(rf'\b{re.escape(skill_lower)}\b', resume_text))
        if count > 0:
            density[skill] = count

    # Sort by frequency descending
    return dict(sorted(density.items(), key=lambda x: x[1], reverse=True))