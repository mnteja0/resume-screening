"""CareerCast Flask web application."""
import os
import sys
from pathlib import Path

from flask import Flask, Response, jsonify, render_template, request

sys.path.insert(0, str(Path(__file__).resolve().parent))

from src.config import CLASSIFIER_LR_PATH, CLASSIFIER_RF_PATH, CLASSIFIER_XGB_PATH, METRICS_PATH
from src.pdf_parser import extract_text_from_file
from predict import CareerPredictor
from src.report import build_html_report
from src.skill_extractor import extract_entities, highlight_entities
from src.utils import clean_text

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024  # 16 MB

predictor = CareerPredictor()


def get_model_metrics():
    """Load model metrics if available."""
    if METRICS_PATH.exists():
        from src.utils import load_pickle
        return load_pickle(METRICS_PATH)
    return {"top1_accuracy": 0, "top3_accuracy": 0}


@app.route("/")
def index():
    """Render main dashboard."""
    metrics = get_model_metrics()
    model_ready = all(
        p.exists()
        for p in (CLASSIFIER_LR_PATH, CLASSIFIER_RF_PATH, CLASSIFIER_XGB_PATH)
    )
    return render_template("index.html", metrics=metrics, model_ready=model_ready)


@app.route("/api/analyze", methods=["POST"])
def analyze():
    """Analyze resume text and return predictions."""
    resume_text = ""

    if "resume_file" in request.files:
        file = request.files["resume_file"]
        if file and file.filename:
            ext = Path(file.filename).suffix.lower()
            if ext not in (".pdf", ".txt", ".md"):
                return jsonify({"error": "Unsupported file type. Use PDF or TXT."}), 400
            temp_path = Path("temp_upload") / file.filename
            temp_path.parent.mkdir(exist_ok=True)
            file.save(str(temp_path))
            try:
                resume_text = extract_text_from_file(temp_path)
            finally:
                temp_path.unlink(missing_ok=True)

    if not resume_text:
        resume_text = request.form.get("resume_text", "").strip()

    # Merge structured profile fields into text for richer analysis
    profile_fields = {
        "skills": request.form.get("skills", ""),
        "education": request.form.get("education", ""),
        "experience": request.form.get("experience", ""),
        "name": request.form.get("name", ""),
    }
    profile_text = "\n".join(
        f"{k}: {v}" for k, v in profile_fields.items() if v.strip()
    )
    if profile_text:
        resume_text = f"{profile_text}\n\n{resume_text}" if resume_text else profile_text

    if not resume_text:
        return jsonify({"error": "Please provide resume text or upload a file."}), 400

    resume_text = clean_text(resume_text)

    if not all(
        p.exists()
        for p in (CLASSIFIER_LR_PATH, CLASSIFIER_RF_PATH, CLASSIFIER_XGB_PATH)
    ):
        return jsonify({
            "error": "Models not trained yet. Run: python train.py"
        }), 503

    try:
        entities = extract_entities(resume_text)
        highlighted_html = highlight_entities(resume_text, entities.all_entities)
        result = predictor.predict(resume_text)

        return jsonify({
            "success": True,
            "highlighted_html": highlighted_html,
            "entities": result["entities"],
            "models": result["models"],
            "ensemble": result["ensemble"],
            "top_prediction": result["top_prediction"],
            "ranked_predictions": result["ranked_predictions"],
            "skill_gap": result["skill_gap"],
            "job_matches": result.get("job_matches", []),
            "metrics": result["metrics"],
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/export-report", methods=["POST"])
def export_report():
    """Export a printable HTML skill-gap and career probability report."""
    payload = request.get_json(silent=True) or {}
    if not payload.get("skill_gap") and not payload.get("top_prediction"):
        return jsonify({"error": "No analysis data to export."}), 400

    html = build_html_report(payload)
    filename = "careercast_skill_gap_report.html"
    return Response(
        html,
        mimetype="text/html",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@app.route("/api/parse", methods=["POST"])
def parse_only():
    """Parse resume with SpaCy NER only (no prediction)."""
    data = request.get_json(silent=True) or {}
    text = data.get("text", "").strip()
    if not text:
        return jsonify({"error": "No text provided."}), 400

    entities = extract_entities(text)
    highlighted_html = highlight_entities(text, entities.all_entities)
    return jsonify({
        "highlighted_html": highlighted_html,
        "entities": {
            "skills": entities.skills,
            "roles": entities.roles,
            "education": entities.education,
            "organizations": entities.organizations,
        },
    })


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 3000))
    app.run(debug=True, host="0.0.0.0", port=port)
