document.addEventListener('DOMContentLoaded', () => {
    const input = document.getElementById('username-input');
    const loader = document.getElementById('loader');
    const errBox = document.getElementById('error-box');
    const dash = document.getElementById('dashboard');
    const mockView = document.getElementById('mock-view');
    const btnStartMock = document.getElementById('btn-start-mock');
    const btnEndMock = document.getElementById('btn-end-mock');
    const mockClock = document.getElementById('mock-clock');
    const mockProbLink = document.getElementById('mock-prob-link');
    const searchSec = document.querySelector('.search-section');

    let currentData = null;
    let mockInterval = null;

    btnStartMock.addEventListener('click', startMockInterview);
    btnEndMock.addEventListener('click', endMockInterview);

    input.addEventListener('keydown', (event) => {
        if (event.key === 'Enter') {
            const username = normalizeUsername(input.value);
            if (username) {
                fetchAnalytics(username);
            }
        }
    });

    function normalizeUsername(value) {
        const trimmed = value.trim();
        if (!trimmed) return '';

        try {
            const url = new URL(trimmed);
            const parts = url.pathname.split('/').filter(Boolean);
            return parts.at(-1) || '';
        } catch {
            return trimmed.replace(/^@/, '');
        }
    }

    function startMockInterview() {
        if (!currentData || !currentData.companyPrep) return;

        const pool = [];
        for (const probs of Object.values(currentData.companyPrep)) {
            probs.forEach((problem) => {
                if (problem.diff === 'Medium') {
                    pool.push(problem);
                }
            });
        }

        if (pool.length === 0) {
            alert("You've already cleared every medium problem in the prep pool.");
            return;
        }

        const selected = pool[Math.floor(Math.random() * pool.length)];
        mockProbLink.innerText = `${selected.title} ->`;
        mockProbLink.href = `https://leetcode.com/problems/${selected.slug}/`;

        searchSec.style.display = 'none';
        dash.style.display = 'none';
        mockView.style.display = 'block';

        let timeLeft = 45 * 60;
        mockClock.innerText = '45 : 00';
        mockClock.style.color = '#eff1f6';

        clearInterval(mockInterval);
        mockInterval = setInterval(() => {
            timeLeft -= 1;
            if (timeLeft <= 0) {
                clearInterval(mockInterval);
                mockClock.innerText = '00 : 00';
                mockClock.style.color = '#ef4743';
                return;
            }

            const minutes = Math.floor(timeLeft / 60).toString().padStart(2, '0');
            const seconds = (timeLeft % 60).toString().padStart(2, '0');
            mockClock.innerText = `${minutes} : ${seconds}`;
        }, 1000);
    }

    function endMockInterview() {
        clearInterval(mockInterval);
        mockView.style.display = 'none';
        searchSec.style.display = 'block';
        dash.style.display = 'block';
    }

    async function fetchAnalytics(username) {
        loader.style.display = 'block';
        errBox.style.display = 'none';
        dash.style.display = 'none';

        try {
            const response = await fetch(`/api/analyze?username=${encodeURIComponent(username)}`);
            const data = await response.json();

            if (!response.ok || !data.success) {
                throw new Error(data.error || 'Failed to fetch user data.');
            }

            currentData = data;
            renderDashboard(data);
        } catch (error) {
            errBox.innerText = error.message;
            errBox.style.display = 'block';
        } finally {
            loader.style.display = 'none';
        }
    }

    function renderDashboard(data) {
        document.getElementById('val-total').innerText = data.solved.All;
        document.getElementById('val-easy').innerText = data.solved.Easy;
        document.getElementById('val-medium').innerText = data.solved.Medium;
        document.getElementById('val-hard').innerText = data.solved.Hard;

        const strengthsBox = document.getElementById('strengths-box');
        strengthsBox.innerHTML = data.strengths.length
            ? data.strengths.map((tag) => `<div class="tag-row"><span class="pill pill-easy">+</span>&nbsp;<span style="color:#eff1f6">${tag}</span></div>`).join('')
            : "<div style='color:#8a8a8a;'>Insufficient data</div>";

        const weaknessesBox = document.getElementById('weaknesses-box');
        weaknessesBox.innerHTML = data.weaknesses.length
            ? data.weaknesses.map((tag) => `<div class="tag-row"><span class="pill pill-hard">-</span>&nbsp;<span style="color:#eff1f6">${tag}</span></div>`).join('')
            : "<div style='color:#8a8a8a;'>Excellent fundamental coverage.</div>";

        const integrityScore = document.getElementById('integrity-score');
        integrityScore.innerText = data.integrity.score;
        integrityScore.style.color = data.integrity.score >= 90 ? '#2cbb5d' : (data.integrity.score >= 60 ? '#ffc01e' : '#ef4743');
        document.getElementById('integrity-status').innerText = data.integrity.statusMsg;

        const flagsBox = document.getElementById('flags-box');
        if (data.integrity.flags.length > 0) {
            flagsBox.innerHTML = data.integrity.flags.map((flag) => `<div style="margin-bottom:5px; margin-left:15px; font-size:13px;">${flag}</div>`).join('');
        } else {
            flagsBox.innerHTML = '<div style="margin-bottom:5px; margin-left:15px; font-size:13px; color:#8a8a8a;">No suspicious timestamps detected in recent submission history.</div>';
        }

        const acsList = document.getElementById('acs-list');
        if (data.recentAcs.length === 0) {
            acsList.innerHTML = '<div class="lc-card" style="color:#8a8a8a;">No recent accepted submissions found.</div>';
        } else {
            acsList.innerHTML = data.recentAcs.map((submission) => {
                const difficulty = submission.difficulty || 'Unknown';
                const difficultyClass = difficulty.toLowerCase();
                const submittedAt = new Date(parseInt(submission.timestamp, 10) * 1000).toLocaleString();
                const tagMarkup = submission.topics
                    .slice(0, 3)
                    .map((topic) => `<span class="pill btn-pill" style="border:none">${topic}</span>`)
                    .join(' ');
                const extraTags = submission.topics.length > 3 ? '...' : '';

                return `<div class="sub-row ${difficultyClass}-b">
                    <div style="flex-grow: 1;">
                        <a href="https://leetcode.com/problems/${submission.titleSlug}/" target="_blank" class="sub-title">${submission.title}</a>
                        <div class="sub-meta">${submittedAt} | ${tagMarkup}${extraTags}</div>
                    </div>
                    <div style="min-width: 80px; text-align: right; display: flex; align-items: center; justify-content: flex-end;">
                        <span class="pill pill-${difficultyClass}">${difficulty}</span>
                    </div>
                </div>`;
            }).join('');
        }

        dash.style.display = 'block';

        const gaugeData = [{
            type: 'indicator',
            mode: 'gauge+number',
            value: data.readinessScore,
            number: { suffix: '%', font: { color: '#eff1f6', size: 35 } },
            gauge: {
                axis: { range: [null, 100], tickwidth: 1, tickcolor: '#8a8a8a' },
                bar: { color: '#ffa116' },
                bgcolor: 'rgba(0,0,0,0)',
                borderwidth: 0,
                steps: [
                    { range: [0, 50], color: 'rgba(255,161,22,0.1)' },
                    { range: [50, 75], color: 'rgba(255,161,22,0.2)' },
                    { range: [75, 100], color: 'rgba(255,161,22,0.3)' }
                ],
                threshold: { line: { color: '#2cbb5d', width: 3 }, thickness: 0.75, value: 90 }
            }
        }];

        const layout = {
            margin: { t: 20, b: 20, l: 20, r: 20 },
            paper_bgcolor: 'rgba(0,0,0,0)',
            plot_bgcolor: 'rgba(0,0,0,0)',
            font: { color: '#eff1f6' }
        };

        Plotly.newPlot('gauge-container', gaugeData, layout, { displayModeBar: false, responsive: true });
    }
});
