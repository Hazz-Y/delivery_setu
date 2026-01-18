// Automatically switch between Localhost (Port 8000) and Vercel (Relative Path)
const API_BASE = (window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1')
    ? 'http://localhost:8000/api'
    : '/api';

// DOM Elements
const stateSelect = document.getElementById('stateSelect');
const districtSelect = document.getElementById('districtSelect');
const analyzeBtn = document.getElementById('analyzeBtn');

// Charts
let riskGaugeChart = null;
let topRiskChart = null;

// Init
document.addEventListener('DOMContentLoaded', () => {
    loadGlobalStats();
    loadStates();
    initCharts();
    loadRiskDistribution();
    loadClusterChart();
});

async function loadGlobalStats() {
    try {
        const res = await fetch(`${API_BASE}/stats`);
        const data = await res.json();
        document.getElementById('statTotal').innerText = data.total_zones;
        document.getElementById('statHigh').innerText = data.high_risk_count;
        loadTopRiskyChart();
    } catch (e) {
        console.error("API Error:", e);
    }
}

async function loadStates() {
    try {
        const res = await fetch(`${API_BASE}/states`);
        const states = await res.json();
        states.forEach(s => {
            const opt = document.createElement('option');
            opt.value = s;
            opt.innerText = s;
            stateSelect.appendChild(opt);
        });
    } catch (e) {
        console.error("API Error:", e);
    }
}

stateSelect.addEventListener('change', async (e) => {
    const state = e.target.value;
    districtSelect.innerHTML = '<option value="">Select District...</option>';
    districtSelect.disabled = true;

    if (state) {
        const res = await fetch(`${API_BASE}/districts/${state}`);
        const districts = await res.json();
        districts.forEach(d => {
            const opt = document.createElement('option');
            opt.value = d;
            opt.innerText = d;
            districtSelect.appendChild(opt);
        });
        districtSelect.disabled = false;
    }
});

analyzeBtn.addEventListener('click', async () => {
    const state = stateSelect.value;
    const district = districtSelect.value;

    if (!state || !district) return alert("Please select both State and District");

    try {
        const res = await fetch(`${API_BASE}/risk?state=${encodeURIComponent(state)}&district=${encodeURIComponent(district)}`);
        if (!res.ok) throw new Error("Not Found");
        const data = await res.json();
        updateDashboard(data);
    } catch (e) {
        alert("Error fetching risk data.");
        console.error(e);
    }
});

function updateDashboard(data) {
    // 1. Hero Section
    document.getElementById('zoneTitle').innerText = `${data.district}, ${data.state}`;
    document.getElementById('riskScoreDisplay').innerText = data.risk_score.toFixed(2);

    const levelBadge = document.getElementById('riskLevelBadge');
    levelBadge.innerText = data.risk_level;
    levelBadge.className = `badge ${getRiskClass(data.risk_level)}`;

    document.getElementById('clusterBadge').innerText = `Cluster ${data.cluster_id}`;

    // Recommendation
    const recText = document.getElementById('recommendationText');
    if (data.risk_level === 'Low') {
        recText.innerHTML = `<span style="color:var(--success)">✅ Safe for Cash on Delivery</span><br>Standard verification sufficient.`;
    } else if (data.risk_level === 'Medium') {
        recText.innerHTML = `<span style="color:var(--warning)">⚠️ OTP Verification Recommended</span><br>Medium risk of address shuffle.`;
    } else {
        recText.innerHTML = `<span style="color:var(--danger)">🚫 Prepaid Only Required</span><br>High address volatility or unknown user base.`;
    }

    // 2. Gauge Chart
    updateGauge(data.risk_score);

    // 3. Metrics
    updateMetric('valAddress', 'barAddress', data.address_update_rate);
    updateMetric('valMobile', 'barMobile', data.mobile_update_rate);
    updateMetric('valBio', 'barBio', data.biometric_update_rate);
    updateMetric('valGrowth', 'barGrowth', data.enrolment_growth_rate); // Might need normalization visually
}

function updateMetric(valId, barId, value) {
    document.getElementById(valId).innerText = value.toFixed(3);
    const pct = Math.min(value * 100, 100); // Assuming normalized 0-1
    document.getElementById(barId).style.width = `${pct}%`;
}

function getRiskClass(level) {
    if (level === 'High') return 'bg-danger'; // define in CSS if needed, using generic badge for now
    return '';
}

function initCharts() {
    // Gauge
    const ctxGauge = document.getElementById('riskGauge').getContext('2d');
    riskGaugeChart = new Chart(ctxGauge, {
        type: 'doughnut',
        data: {
            labels: ['Risk', 'Safe'],
            datasets: [{
                data: [0, 100],
                backgroundColor: ['#ff2a6d', '#333'],
                borderWidth: 0
            }]
        },
        options: {
            rotation: -90,
            circumference: 180,
            cutout: '70%',
            plugins: { legend: { display: false }, tooltip: { enabled: false } }
        }
    });
}

function updateGauge(score) {
    riskGaugeChart.data.datasets[0].data = [score, 1 - score];
    // Color logic
    let color = '#05ffa1';
    if (score > 0.33) color = '#ffb300';
    if (score > 0.66) color = '#ff2a6d';
    riskGaugeChart.data.datasets[0].backgroundColor[0] = color;
    riskGaugeChart.update();
}

async function loadTopRiskyChart() {
    const res = await fetch(`${API_BASE}/top-risky`);
    const data = await res.json();

    const ctx = document.getElementById('topRiskChart').getContext('2d');
    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: data.map(d => d.district),
            datasets: [{
                label: 'Risk Score',
                data: data.map(d => d.risk_score),
                backgroundColor: 'rgba(37, 99, 235, 0.7)',
                borderColor: '#2563EB',
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            scales: {
                y: { beginAtZero: true, grid: { color: '#E2E8F0' }, ticks: { color: '#64748B' } },
                x: { grid: { display: false }, ticks: { color: '#64748B' } }
            },
            plugins: {
                legend: { labels: { color: '#0F172A' } }
            }
        }
    });
}

async function loadRiskDistribution() {
    try {
        const res = await fetch(`${API_BASE}/risk-distribution`);
        const data = await res.json();

        const ctx = document.getElementById('riskDistChart').getContext('2d');
        new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: ['Low Risk', 'Medium Risk', 'High Risk'],
                datasets: [{
                    data: [data.Low || 0, data.Medium || 0, data.High || 0],
                    backgroundColor: [
                        'rgba(16, 185, 129, 0.8)',
                        'rgba(245, 158, 11, 0.8)',
                        'rgba(239, 68, 68, 0.8)'
                    ],
                    borderColor: [
                        '#10B981',
                        '#F59E0B',
                        '#EF4444'
                    ],
                    borderWidth: 2
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: true,
                aspectRatio: 1.5,
                plugins: {
                    legend: {
                        position: 'bottom',
                        labels: { color: '#0F172A', padding: 15, font: { size: 12 } }
                    },
                    tooltip: {
                        callbacks: {
                            label: function (context) {
                                const label = context.label || '';
                                const value = context.parsed || 0;
                                const total = context.dataset.data.reduce((a, b) => a + b, 0);
                                const percentage = ((value / total) * 100).toFixed(1);
                                return `${label}: ${value} zones (${percentage}%)`;
                            }
                        }
                    }
                }
            }
        });
    } catch (e) {
        console.error("Risk Distribution API Error:", e);
    }
}

async function loadClusterChart() {
    try {
        const res = await fetch(`${API_BASE}/cluster-stats`);
        const data = await res.json();

        const ctx = document.getElementById('clusterChart').getContext('2d');
        new Chart(ctx, {
            type: 'bar',
            data: {
                labels: data.map(d => `Cluster ${d.cluster_id}`),
                datasets: [{
                    label: 'Avg Risk Score',
                    data: data.map(d => d.avg_risk_score),
                    backgroundColor: 'rgba(37, 99, 235, 0.7)',
                    borderColor: '#2563EB',
                    borderWidth: 1
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: true,
                aspectRatio: 2,
                scales: {
                    y: {
                        beginAtZero: true,
                        max: 1,
                        grid: { color: '#E2E8F0' },
                        ticks: { color: '#64748B' },
                        title: { display: true, text: 'Risk Score', color: '#0F172A' }
                    },
                    x: {
                        grid: { display: false },
                        ticks: { color: '#64748B' }
                    }
                },
                plugins: {
                    legend: {
                        labels: { color: '#0F172A' }
                    },
                    tooltip: {
                        callbacks: {
                            afterLabel: function (context) {
                                const clusterData = data[context.dataIndex];
                                return `Zones: ${clusterData.zone_count}`;
                            }
                        }
                    }
                }
            }
        });
    } catch (e) {
        console.error("Cluster Chart API Error:", e);
    }
}
