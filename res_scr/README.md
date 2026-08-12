# CareerCast

AI-powered career path prediction system that ingests a user's professional profile and applies **SpaCy NER** and **Logistic Regression** to predict the most suitable career paths.

![CareerCast Dashboard](static/img/preview.png)

## Features

- **Resume Parsing (SpaCy NER)** — Extracts skills, roles, and education with color-coded highlights
- **Career Prediction (Logistic Regression)** — Predicts the best-suited career with probability rankings
- **Skill Gap Analysis** — Shows matched and missing skills for the top predicted career
- **Profile Form** — Structured ingestion with validation for name, skills, education, and experience
- **File Upload** — Supports PDF and TXT resume uploads
- **Dark Theme UI** — Modern dashboard matching the CareerCast design

## Project Structure

```
careercast/
├── app.py                     # Flask web application
├── train.py                   # Train Logistic Regression model
├── predict.py                 # Resume scoring & prediction
├── generate_data.py           # Generate sample training data
├── requirements.txt
├── README.md
│
├── data/
│   ├── resumes.csv            # Historical career dataset
│   └── job_descriptions.csv   # Job requirements
│
├── models/                    # Trained models (generated)
│   ├── tfidf.pkl
│   ├── classifier.pkl
│   ├── label_encoder.pkl
│   └── metrics.pkl
│
├── src/
│   ├── config.py              # Configuration & constants
│   ├── preprocess.py          # Text preprocessing
│   ├── pdf_parser.py          # PDF text extraction
│   ├── skill_extractor.py     # SpaCy NER extraction
│   ├── matcher.py             # Skill-to-job matching
│   ├── ranker.py              # Career ranking
│   └── utils.py               # Utility functions
│
├── templates/
│   └── index.html             # Main dashboard
│
└── static/
    ├── css/style.css
    └── js/main.js
```

## Setup

### 1. Create virtual environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

### 3. Generate training data

```bash
python generate_data.py
```

### 4. Train the model

```bash
python train.py
```

This trains a TF-IDF + Logistic Regression classifier and saves models to `models/`. You will see accuracy metrics printed to the console.

### 5. Run the web app

```bash
python app.py
```

Open **http://localhost:3000** in your browser.

## Usage

1. Paste your resume text or upload a PDF/TXT file
2. Optionally fill in structured profile fields (name, skills, education, experience)
3. Click **Analyze Resume**
4. View:
   - **Left panel**: SpaCy NER parsing with color-coded skills (cyan), roles (green), and education (yellow)
   - **Right panel**: Logistic Regression predictions with probability bar chart and skill gap analysis

## Model Details

| Component | Technology |
|-----------|-----------|
| NER Extraction | SpaCy `en_core_web_sm` + custom EntityRuler |
| Feature Engineering | TF-IDF (5000 features, bigrams) |
| Classifier | Logistic Regression (balanced class weights) |
| Careers | 8 categories: Data Scientist, Software Engineer, Business Analyst, Data Analyst, Product Manager, ML Engineer, DevOps Engineer, UX Designer |

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Main dashboard |
| POST | `/api/analyze` | Full resume analysis (NER + prediction) |
| POST | `/api/parse` | NER parsing only (JSON body: `{"text": "..."}`) |

## License

MIT
