/**
 * CareerCast — Frontend logic
 */

document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('analyzeForm');
    const fileInput = document.getElementById('resume_file');
    const fileName = document.getElementById('fileName');
    const loadingOverlay = document.getElementById('loadingOverlay');
    const dashboard = document.getElementById('dashboard');
    const toast = document.getElementById('toast');

    // File input display
    fileInput.addEventListener('change', () => {
        if (fileInput.files.length > 0) {
            fileName.textContent = fileInput.files[0].name;
        } else {
            fileName.textContent = '';
        }
    });

    // Form submission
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
    // Parsing output with NER highlights
    const parsingOutput = document.getElementById('parsingOutput');
    parsingOutput.innerHTML = data.highlighted_html || '<p>No text to display.</p>';

    // Model accuracy
    const metrics = data.metrics || {};
    const topAcc = document.getElementById('topAccuracy');
    if (topAcc && metrics.top1_accuracy !== undefined) {
        topAcc.textContent = metrics.top1_accuracy + '%';
    }

    // Prediction bar chart
    const chartContainer = document.getElementById('predictionsChart');
    chartContainer.innerHTML = '';

    const predictions = data.ranked_predictions || [];
    const maxProb = predictions.length > 0 ? predictions[0].probability : 100;

    predictions.forEach((pred, index) => {
        const row = document.createElement('div');
        row.className = 'bar-row';
        row.style.animationDelay = `${index * 0.1}s`;

        const barWidth = maxProb > 0 ? (pred.probability / maxProb) * 100 : 0;

        row.innerHTML = `
            <span class="bar-label">${escapeHtml(pred.career)}</span>
            <div class="bar-track">
                <div class="bar-fill" style="width: 0%"></div>
            </div>
            <span class="bar-value">${pred.probability}%</span>
        `;

        chartContainer.appendChild(row);

        // Animate bar
        requestAnimationFrame(() => {
            setTimeout(() => {
                row.querySelector('.bar-fill').style.width = barWidth + '%';
            }, 100 + index * 150);
        });
    });

    // Top prediction
    const topPred = data.top_prediction || {};
    const topPredictionEl = document.getElementById('topPrediction');
    topPredictionEl.innerHTML = `
        <h3>Best Suited Career</h3>
        <div class="career-name">${escapeHtml(topPred.career || 'Unknown')}</div>
        <p style="color: var(--text-secondary); font-size: 0.85rem; margin-top: 0.3rem;">
            Confidence: ${topPred.probability || 0}%
        </p>
    `;

    // Skill gap analysis
    const skillGap = data.skill_gap || {};
    const skillGapEl = document.getElementById('skillGap');

    let gapHtml = `<h3>Skill Gap Analysis — ${escapeHtml(skillGap.career || '')}</h3>`;

    if (skillGap.matched_skills && skillGap.matched_skills.length > 0) {
        gapHtml += `<p style="font-size: 0.78rem; color: var(--text-muted); margin-bottom: 0.3rem;">Matched Skills</p>`;
        gapHtml += '<div class="gap-tags">';
        skillGap.matched_skills.forEach(s => {
            gapHtml += `<span class="tag tag-matched">${escapeHtml(s)}</span>`;
        });
        gapHtml += '</div>';
    }

    if (skillGap.missing_skills && skillGap.missing_skills.length > 0) {
        gapHtml += `<p style="font-size: 0.78rem; color: var(--text-muted); margin-bottom: 0.3rem;">Skills to Develop</p>`;
        gapHtml += '<div class="gap-tags">';
        skillGap.missing_skills.slice(0, 8).forEach(s => {
            gapHtml += `<span class="tag tag-missing">${escapeHtml(s)}</span>`;
        });
        gapHtml += '</div>';
    }

    skillGapEl.innerHTML = gapHtml;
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
