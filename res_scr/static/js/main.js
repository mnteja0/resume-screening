/**
 * CareerCast — Frontend logic
 */

const MODEL_ORDER = ['logistic_regression', 'random_forest', 'xgboost'];
const MODEL_COLORS = {
    logistic_regression: '#3b82f6',
    random_forest: '#10b981',
    xgboost: '#f59e0b',
};

document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('analyzeForm');
    const fileInput = document.getElementById('resume_file');
    const fileName = document.getElementById('fileName');
    const loadingOverlay = document.getElementById('loadingOverlay');
    const dashboard = document.getElementById('dashboard');
    const toast = document.getElementById('toast');

    fileInput.addEventListener('change', () => {
        if (fileInput.files.length > 0) {
            fileName.textContent = fileInput.files[0].name;
        } else {
            fileName.textContent = '';
        }
    });

    form.addEventListener('submit', async (e) => {
        e.preventDefault();

        const resumeText = document.getElementById('resume_text').value.trim();
        const hasFile = fileInput.files.length > 0;

        if (!resumeText && !hasFile) {
            showToast('Please paste your resume or upload a file.');
            return;
        }

        loadingOverlay.style.display = 'flex';
        document.getElementById('analyzeBtn').disabled = true;

        try {
            const formData = new FormData(form);
            const response = await fetch('/api/analyze', {
                method: 'POST',
                body: formData,
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || 'Analysis failed.');
            }

            renderResults(data);
            dashboard.style.display = 'block';
            dashboard.scrollIntoView({ behavior: 'smooth' });

        } catch (err) {
            showToast(err.message);
        } finally {
            loadingOverlay.style.display = 'none';
            document.getElementById('analyzeBtn').disabled = false;
        }
    });
});

function renderResults(data) {
    const parsingOutput = document.getElementById('parsingOutput');
    parsingOutput.innerHTML = data.highlighted_html || '<p>No text to display.</p>';

    renderEnsemble(data.ensemble || {}, data.top_prediction || {});
    renderAllModels(data.models || {}, data.metrics || {});
    renderSkillGap(data.skill_gap || {});
}

function renderEnsemble(ensemble, topPred) {
    const el = document.getElementById('ensembleSummary');
    const top = ensemble.top_prediction || topPred;
    const predictions = ensemble.ranked_predictions || dataFallbackPredictions(top);

    el.innerHTML = `
        <div class="ensemble-card">
            <h3>Ensemble Consensus</h3>
            <div class="ensemble-top">
                <span class="career-name">${escapeHtml(top.career || 'Unknown')}</span>
                <span class="confidence-badge">${top.probability || 0}% confidence</span>
            </div>
            <div class="predictions-chart ensemble-chart" id="ensembleChart"></div>
        </div>
    `;

    renderBarChart(document.getElementById('ensembleChart'), predictions, '#6366f1');
}

function renderAllModels(models, allMetrics) {
    const grid = document.getElementById('modelsGrid');
    grid.innerHTML = '';

    MODEL_ORDER.forEach((key, index) => {
        const model = models[key];
        if (!model) return;

        const card = document.createElement('div');
        card.className = 'model-card';
        card.style.animationDelay = `${index * 0.1}s`;

        const metrics = model.metrics || {};
        const top1 = metrics.top1_accuracy ?? allMetrics[key]?.top1_accuracy ?? '—';
        const color = MODEL_COLORS[key] || '#3b82f6';

        card.innerHTML = `
            <div class="model-card-header">
                <h4>${escapeHtml(model.display_name || key)}</h4>
                <span class="model-accuracy">Top-1: ${top1}%</span>
            </div>
            <div class="model-top-pred">
                <span class="model-career">${escapeHtml(model.top_prediction?.career || 'Unknown')}</span>
                <span class="model-conf">${model.top_prediction?.probability || 0}%</span>
            </div>
            <div class="predictions-chart model-chart"></div>
        `;

        grid.appendChild(card);
        renderBarChart(
            card.querySelector('.model-chart'),
            model.ranked_predictions || [],
            color
        );
    });
}

function renderBarChart(container, predictions, barColor) {
    if (!container) return;
    container.innerHTML = '';

    const maxProb = predictions.length > 0 ? predictions[0].probability : 100;

    predictions.forEach((pred, index) => {
        const row = document.createElement('div');
        row.className = 'bar-row';
        row.style.animationDelay = `${index * 0.08}s`;

        const barWidth = maxProb > 0 ? (pred.probability / maxProb) * 100 : 0;

        row.innerHTML = `
            <span class="bar-label">${escapeHtml(pred.career)}</span>
            <div class="bar-track">
                <div class="bar-fill" style="width: 0%; background: ${barColor}"></div>
            </div>
            <span class="bar-value">${pred.probability}%</span>
        `;

        container.appendChild(row);

        requestAnimationFrame(() => {
            setTimeout(() => {
                row.querySelector('.bar-fill').style.width = barWidth + '%';
            }, 100 + index * 100);
        });
    });
}

function renderSkillGap(skillGap) {
    const skillGapEl = document.getElementById('skillGap');

    let gapHtml = `<h3>Skill Gap Analysis — ${escapeHtml(skillGap.career || '')}</h3>`;

    if (skillGap.matched_skills && skillGap.matched_skills.length > 0) {
        gapHtml += `<p class="gap-label">Matched Skills</p>`;
        gapHtml += '<div class="gap-tags">';
        skillGap.matched_skills.forEach(s => {
            gapHtml += `<span class="tag tag-matched">${escapeHtml(s)}</span>`;
        });
        gapHtml += '</div>';
    }

    if (skillGap.missing_skills && skillGap.missing_skills.length > 0) {
        gapHtml += `<p class="gap-label">Skills to Develop</p>`;
        gapHtml += '<div class="gap-tags">';
        skillGap.missing_skills.slice(0, 8).forEach(s => {
            gapHtml += `<span class="tag tag-missing">${escapeHtml(s)}</span>`;
        });
        gapHtml += '</div>';
    }

    skillGapEl.innerHTML = gapHtml;
}

function dataFallbackPredictions(topPred) {
    if (topPred && topPred.career) {
        return [topPred];
    }
    return [];
}

function showToast(message) {
    const toast = document.getElementById('toast');
    toast.textContent = message;
    toast.style.display = 'block';
    setTimeout(() => {
        toast.style.display = 'none';
    }, 4000);
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}
