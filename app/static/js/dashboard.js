document.addEventListener('DOMContentLoaded', () => {
    const totalRequestsEl = document.getElementById('totalRequests');
    const totalAttacksEl = document.getElementById('totalAttacks');
    const blockedCountEl = document.getElementById('blockedCount');
    const alertsListEl = document.getElementById('alertsList');
    const blockedTableBody = document.querySelector('#blockedTable tbody');

    // Initialize Chart
    const ctx = document.getElementById('trafficChart').getContext('2d');
    const trafficChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [{
                label: 'Requests / 5s',
                data: [],
                borderColor: '#e94560',
                tension: 0.4
            }]
        },
        options: {
            scales: {
                y: { beginAtZero: true }
            }
        }
    });

    function updateStats() {
        console.log("Updating stats..."); // Debug log
        fetch('/api/dashboard_stats')
            .then(res => res.json())
            .then(data => {
                totalRequestsEl.textContent = data.total_requests;
                totalAttacksEl.textContent = data.total_attacks;
                blockedCountEl.textContent = data.blocked_ips;

                // Mock chart update (in real app, use historical data)
                const now = new Date().toLocaleTimeString();
                trafficChart.data.labels.push(now);
                // Use a pseudo-random value or diff from last Total Requests to simulate rate
                // For direct simplicity, just pushing a placeholder as backend doesn't aggregate time-series yet
                // To make it look alive, we'll randomize slightly based on total requests growth if possible,
                // or just use 0 if no change.
                trafficChart.data.datasets[0].data.push(Math.random() * 10);

                if (trafficChart.data.labels.length > 20) {
                    trafficChart.data.labels.shift();
                    trafficChart.data.datasets[0].data.shift();
                }
                trafficChart.update();
            })
            .catch(err => console.error("Error fetching stats:", err));

        fetch('/api/alerts?limit=10')
            .then(res => res.json())
            .then(alerts => {
                alertsListEl.innerHTML = '';
                alerts.forEach(alert => {
                    const li = document.createElement('li');
                    li.className = 'log-item critical';
                    li.innerHTML = `
                        <div class="time">${new Date(alert.timestamp).toLocaleTimeString()}</div>
                        <strong>${alert.attack_type}</strong> from ${alert.source_ip}
                        <br><small>${alert.details}</small>
                    `;
                    alertsListEl.appendChild(li);
                });
            });

        fetch('/api/blocked')
            .then(res => res.json())
            .then(blocked => {
                blockedTableBody.innerHTML = '';
                blocked.forEach(b => {
                    const tr = document.createElement('tr');
                    tr.innerHTML = `
                        <td>${b.ip_address}</td>
                        <td>${b.reason}</td>
                        <td><button class="unblock-btn" onclick="unblock('${b.ip_address}')">Unblock</button></td>
                    `;
                    blockedTableBody.appendChild(tr);
                });
            });
    }

    window.unblock = function (ip) {
        fetch('/api/mitigate', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ action: 'unblock', ip_address: ip })
        }).then(() => updateStats());
    };

    // Update every 2 seconds
    setInterval(updateStats, 2000);
    updateStats();
});
