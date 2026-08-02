"""CareerCast configuration."""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# Data paths
DATA_DIR = BASE_DIR / "data"
RESUMES_CSV = DATA_DIR / "resumes.csv"
JOB_DESCRIPTIONS_CSV = DATA_DIR / "job_descriptions.csv"

# Model paths
MODELS_DIR = BASE_DIR / "models"
TFIDF_PATH = MODELS_DIR / "tfidf.pkl"
CLASSIFIER_PATH = MODELS_DIR / "classifier.pkl"
METRICS_PATH = MODELS_DIR / "metrics.pkl"
LABEL_ENCODER_PATH = MODELS_DIR / "label_encoder.pkl"

# SpaCy model
SPACY_MODEL = "en_core_web_sm"

# Career categories
CAREER_LABELS = [
    "Data Scientist",
    "Software Engineer",
    "Business Analyst",
    "Data Analyst",
    "Product Manager",
    "Machine Learning Engineer",
    "DevOps Engineer",
    "UX Designer",
]

# Entity highlight colors (matching UI)
ENTITY_COLORS = {
    "SKILL": "#00bcd4",       # cyan/teal
    "ROLE": "#4caf50",        # green
    "EDUCATION": "#ffc107",   # yellow/gold
    "ORG": "#9c27b0",         # purple for organizations
    "DEGREE": "#ffc107",
}

# Common skills for EntityRuler
SKILLS = [
    "Python", "Java", "JavaScript", "TypeScript", "C++", "C#", "Go", "Rust", "Ruby", "PHP", "Swift", "Kotlin",
    "Machine Learning", "Deep Learning", "Natural Language Processing", "NLP", "Computer Vision",
    "SQL", "NoSQL", "MongoDB", "PostgreSQL", "MySQL", "Redis", "Elasticsearch",
    "Data Visualization", "Tableau", "Power BI", "Matplotlib", "Seaborn", "Plotly",
    "TensorFlow", "PyTorch", "Keras", "Scikit-learn", "Pandas", "NumPy", "Spark", "Hadoop",
    "AWS", "Azure", "GCP", "Docker", "Kubernetes", "CI/CD", "Git", "Linux",
    "React", "Angular", "Vue.js", "Node.js", "Django", "Flask", "FastAPI", "Spring Boot",
    "Agile", "Scrum", "JIRA", "REST API", "GraphQL", "Microservices",
    "Statistics", "A/B Testing", "Data Mining", "ETL", "Data Warehousing",
    "Figma", "Adobe XD", "UI/UX Design", "Wireframing", "Prototyping",
    "Excel", "R", "MATLAB", "SAS", "SPSS",
    "Communication", "Leadership", "Problem Solving", "Teamwork", "Project Management",
]

ROLES = [
    "Data Scientist", "Data Analyst", "Software Engineer", "Software Developer",
    "Full Stack Developer", "Frontend Developer", "Backend Developer",
    "Machine Learning Engineer", "ML Engineer", "DevOps Engineer", "SRE",
    "Business Analyst", "Product Manager", "Project Manager", "Scrum Master",
    "UX Designer", "UI Designer", "Data Engineer", "Cloud Engineer",
    "Data Scientist Intern", "Software Engineer Intern", "Research Assistant",
    "Senior Software Engineer", "Lead Data Scientist", "Technical Lead",
]

EDUCATION = [
    "B.S. Computer Science", "B.S.", "B.A.", "B.Tech", "B.E.",
    "M.S.", "M.A.", "M.Tech", "MBA", "Ph.D.", "PhD",
    "Master of Science", "Master of Science in Data Science",
    "Bachelor of Science", "Bachelor of Arts", "Bachelor of Engineering",
    "Master of Business Administration", "Associate Degree",
    "Computer Science", "Data Science", "Information Technology",
    "Electrical Engineering", "Mechanical Engineering",
    "University of California, Berkeley", "Stanford University", "MIT",
    "Carnegie Mellon University", "Georgia Tech", "University of Washington",
]

# TF-IDF settings
TFIDF_MAX_FEATURES = 5000
TFIDF_NGRAM_RANGE = (1, 2)

# Train/test split
TEST_SIZE = 0.2
RANDOM_STATE = 42
