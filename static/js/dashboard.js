// Dashboard Statistics Charts
document.addEventListener('DOMContentLoaded', function() {
    
    // Theme colors
    const colors = {
        blue: 'rgba(102, 126, 234, 0.8)',
        green: 'rgba(72, 187, 120, 0.8)',
        yellow: 'rgba(245, 158, 11, 0.8)',
        purple: 'rgba(139, 92, 246, 0.8)',
        orange: 'rgba(249, 115, 22, 0.8)',
        teal: 'rgba(20, 184, 166, 0.8)',
        pink: 'rgba(236, 72, 153, 0.8)',
        red: 'rgba(239, 68, 68, 0.8)'
    };
    
    // Chart defaults
    Chart.defaults.font.family = "'Segoe UI', Tahoma, Geneva, Verdana, sans-serif";
    Chart.defaults.font.size = 13;
    
    // Get data from data attributes
    const labChart = document.getElementById('labChart');
    const monthChart = document.getElementById('monthChart');
    const hourChart = document.getElementById('hourChart');
    const statusChart = document.getElementById('statusChart');
    const weekdayChart = document.getElementById('weekdayChart');
    
    // 1. Booking per Lab (Bar Chart)
    if (labChart) {
        new Chart(labChart, {
            type: 'bar',
            data: {
                labels: JSON.parse(labChart.dataset.labels),
                datasets: [{
                    label: 'Jumlah Booking',
                    data: JSON.parse(labChart.dataset.data),
                    backgroundColor: [colors.blue, colors.green, colors.purple, colors.orange],
                    borderRadius: 8
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: { stepSize: 1 }
                    }
                }
            }
        });
    }
    
    // 2. Booking per Bulan (Line Chart)
    if (monthChart) {
        new Chart(monthChart, {
            type: 'line',
            data: {
                labels: JSON.parse(monthChart.dataset.labels),
                datasets: [{
                    label: 'Booking per Bulan',
                    data: JSON.parse(monthChart.dataset.data),
                    borderColor: colors.blue,
                    backgroundColor: 'rgba(102, 126, 234, 0.1)',
                    tension: 0.4,
                    fill: true,
                    borderWidth: 3
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: { stepSize: 1 }
                    }
                }
            }
        });
    }
    
    // 3. Jam Tersibuk (Horizontal Bar Chart)
    if (hourChart) {
        new Chart(hourChart, {
            type: 'bar',
            data: {
                labels: JSON.parse(hourChart.dataset.labels),
                datasets: [{
                    label: 'Jumlah Booking',
                    data: JSON.parse(hourChart.dataset.data),
                    backgroundColor: colors.orange,
                    borderRadius: 8
                }]
            },
            options: {
                indexAxis: 'y',
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false }
                },
                scales: {
                    x: {
                        beginAtZero: true,
                        ticks: { stepSize: 1 }
                    }
                }
            }
        });
    }
    
    // 4. Status Distribution (Doughnut Chart)
    if (statusChart) {
        new Chart(statusChart, {
            type: 'doughnut',
            data: {
                labels: JSON.parse(statusChart.dataset.labels),
                datasets: [{
                    data: JSON.parse(statusChart.dataset.data),
                    backgroundColor: [colors.green, colors.yellow, colors.red, colors.purple],
                    borderWidth: 2,
                    borderColor: '#fff'
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'bottom'
                    }
                }
            }
        });
    }
    
    // 5. Booking per Hari (Radar Chart)
    if (weekdayChart) {
        new Chart(weekdayChart, {
            type: 'radar',
            data: {
                labels: JSON.parse(weekdayChart.dataset.labels),
                datasets: [{
                    label: 'Booking',
                    data: JSON.parse(weekdayChart.dataset.data),
                    backgroundColor: 'rgba(139, 92, 246, 0.2)',
                    borderColor: colors.purple,
                    borderWidth: 2,
                    pointBackgroundColor: colors.purple,
                    pointRadius: 4
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    r: {
                        beginAtZero: true,
                        ticks: { stepSize: 1 }
                    }
                }
            }
        });
    }
});