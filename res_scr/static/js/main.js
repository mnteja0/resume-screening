/**
 * CareerCast — Frontend logic
 */

const MODEL_ORDER = ['logistic_regression', 'random_forest', 'xgboost'];
const MODEL_COLORS = {
    logistic_regression: '#3b82f6',
    random_forest: '#10b981',
    xgboost: '#f59e0b',
};

let lastAnalysis = null;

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

            lastAnalysis = data;
            lastAnalysis.candidate_name = document.getElementById('name').value.trim() || 'Candidate';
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

    document.getElementById('exportReportBtn').addEventListener('click', exportHtmlReport);
    document.getElementById('exportJsonBtn').addEventListener('click', exportJsonReport);
});

function renderResults(data) {
    const parsingOutput = document.getElementById('parsingOutput');
    parsingOutput.innerHTML = data.highlighted_html || '<p>No text to display.</p>';

    renderEnsemble(data.ensemble || {}, data.top_prediction || {});
    renderAllModels(data.models || {}, data.metrics || {});
    renderSkillGap(data.skill_gap || {}, data.ranked_predictions || []);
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

function renderSkillGap(skillGap, rankedPredictions) {
    const skillGapEl = document.getElementById('skillGap');
    const matchScore = skillGap.match_score || 0;
    const careerProb = skillGap.career_probability || 0;
    const ranked = rankedPredictions || [];

    let gapHtml = `
        <div class="gap-layout">
            <div class="gap-main">
                <p class="gap-summary">${escapeHtml(skillGap.summary || 'No skill gap summary available.')}</p>
                <div class="gap-kpis">
                    <div class="kpi-card">
                        <span>Target career</span>
                        <strong>${escapeHtml(skillGap.career || 'Unknown')}</strong>
                    </div>
                    <div class="kpi-card">
                        <span>Career probability</span>
                        <strong>${careerProb}%</strong>
                    </div>
                    <div class="kpi-card">
                        <span>Skill alignment</span>
                        <strong>${matchScore}%</strong>
                    </div>
                    <div class="kpi-card">
                        <span>Readiness</span>
                        <strong>${escapeHtml(skillGap.readiness || '—')}</strong>
                    </div>
                </div>
                <div class="alignment-meter">
                    <div class="alignment-fill" style="width: ${Math.min(matchScore, 100)}%"></div>
                </div>
                <p class="gap-label">Matched skills (${skillGap.matched_count || 0})</p>
                <div class="gap-tags">${renderTags(skillGap.matched_skills, 'tag-matched')}</div>
                <p class="gap-label">Skills to develop (${skillGap.missing_count || 0})</p>
                <div class="gap-tags">${renderTags(skillGap.missing_skills, 'tag-missing')}</div>
                <h3 class="suggest-title">Actionable improvement plan</h3>
                <div class="suggest-list">${renderSuggestions(skillGap.suggestions || [])}</div>
            </div>
            <div class="gap-viz">
                <h3>Career probability</h3>
                <div class="prob-bars" id="careerProbChart"></div>
                <h3 class="align-title">Skill alignment by career</h3>
                <div class="prob-bars" id="alignmentChart"></div>
            </div>
        </div>
    `;

    skillGapEl.innerHTML = gapHtml;

    renderBarChart(document.getElementById('careerProbChart'), ranked, '#6366f1');
    const alignments = (skillGap.career_alignments || []).slice(0, 6).map((row) => ({
        career: row.career,
        probability: row.skill_alignment,
    }));
    renderBarChart(document.getElementById('alignmentChart'), alignments, '#10b981');
}

function renderTags(items, cssClass) {
    if (!items || items.length === 0) {
        return '<span class="muted-inline">None listed</span>';
    }
    return items.map((s) => `<span class="tag ${cssClass}">${escapeHtml(s)}</span>`).join('');
}

function renderSuggestions(suggestions) {
    if (!suggestions.length) {
        return '<p class="gap-label">No competency gaps for this target role.</p>';
    }
    return suggestions.map((s) => `
        <article class="suggest-card">
            <div class="suggest-head">
                <h4>${escapeHtml(s.skill || '')}</h4>
                <span class="prio prio-${escapeHtml((s.priority || 'low').toLowerCase())}">${escapeHtml(s.priority || '')}</span>
            </div>
            <p class="suggest-action">${escapeHtml(s.action || '')}</p>
            <p class="suggest-meta">${escapeHtml(s.difficulty || '')} · ${escapeHtml(s.effort || '')}</p>
            <p class="suggest-meta">Resource: ${escapeHtml(s.resource || '')}</p>
            <p class="suggest-why">${escapeHtml(s.why || '')}</p>
        </article>
    `).join('');
}

async function exportHtmlReport() {
    if (!lastAnalysis) {
        showToast('Analyze a resume before exporting a report.');
        return;
    }
    try {
        const response = await fetch('/api/export-report', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(lastAnalysis),
        });
        if (!response.ok) {
            const err = await response.json().catch(() => ({}));
            throw new Error(err.error || 'Export failed.');
        }
        const blob = await response.blob();
        downloadBlob(blob, 'careercast_skill_gap_report.html');
    } catch (err) {
        showToast(err.message);
    }
}

function exportJsonReport() {
    if (!lastAnalysis) {
        showToast('Analyze a resume before exporting a report.');
        return;
    }
    const blob = new Blob([JSON.stringify(lastAnalysis, null, 2)], { type: 'application/json' });
    downloadBlob(blob, 'careercast_skill_gap_report.json');
}

function downloadBlob(blob, filename) {
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    link.remove();
    URL.revokeObjectURL(url);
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
