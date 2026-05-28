// Gym Workout Tracker - Main JavaScript

// Dark Mode
function toggleDarkMode() {
    document.body.classList.toggle('dark-mode');
    const isDark = document.body.classList.contains('dark-mode');
    localStorage.setItem('darkMode', isDark);
    const btn = document.getElementById('darkModeBtn');
    if (btn) {
        btn.innerHTML = isDark ? '☀️ Light Mode' : '🌙 Dark Mode';
    }
}

// Check saved dark mode preference on load
document.addEventListener('DOMContentLoaded', function() {
    if (localStorage.getItem('darkMode') === 'true') {
        document.body.classList.add('dark-mode');
        const btn = document.getElementById('darkModeBtn');
        if (btn) {
            btn.innerHTML = '☀️ Light Mode';
        }
    }
});

// Loading functions
function showLoading() {
    const overlay = document.getElementById('loadingOverlay');
    if (overlay) {
        overlay.style.display = 'block';
    }
}

function hideLoading() {
    const overlay = document.getElementById('loadingOverlay');
    if (overlay) {
        overlay.style.display = 'none';
    }
}

// Alert/Toast notification
function showAlert(message, type = 'success') {
    const alertContainer = document.getElementById('alertContainer');
    if (alertContainer) {
        alertContainer.innerHTML = `
            <div class="alert alert-${type} alert-dismissible fade show fade-in" role="alert">
                <i class="bi bi-${type === 'success' ? 'check-circle' : 'exclamation-circle'}"></i>
                ${message}
                <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
            </div>
        `;
        setTimeout(() => {
            const alert = alertContainer.querySelector('.alert');
            if (alert) {
                alert.remove();
            }
        }, 5000);
    }
}

// Confirm dialog
function confirmAction(message, callback) {
    if (confirm(message)) {
        callback();
    }
}

// Delete confirmation helper
function confirmDelete(message, callback) {
    confirmAction(message || 'Are you sure you want to delete this?', callback);
}

// Format date
function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'long',
        day: 'numeric'
    });
}

// Format time
function formatTime(dateString) {
    const date = new Date(dateString);
    return date.toLocaleTimeString('en-US', {
        hour: '2-digit',
        minute: '2-digit'
    });
}

// Format date and time
function formatDateTime(dateString) {
    return formatDate(dateString) + ' at ' + formatTime(dateString);
}

// Get motivational quote
function getMotivationQuote() {
    $.ajax({
        url: '/motivation',
        method: 'GET',
        success: function(response) {
            const quoteEl = document.getElementById('motivationQuote');
            if (quoteEl) {
                quoteEl.textContent = response.quote;
                quoteEl.classList.add('fade-in');
            }
        }
    });
}

// Export data
function exportData() {
    showLoading();
    $.ajax({
        url: '/export',
        method: 'GET',
        success: function(response) {
            hideLoading();
            if (response.success) {
                const blob = new Blob([response.content], { type: 'text/plain' });
                const url = window.URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url;
                a.download = response.filename;
                document.body.appendChild(a);
                a.click();
                window.URL.revokeObjectURL(url);
                document.body.removeChild(a);
                showAlert('Report exported successfully!', 'success');
            } else {
                showAlert('Error exporting data', 'danger');
            }
        },
        error: function() {
            hideLoading();
            showAlert('Error exporting data', 'danger');
        }
    });
}

// Load dashboard stats
function loadDashboardStats() {
    $.ajax({
        url: '/api/dashboard_stats',
        method: 'GET',
        success: function(response) {
            const elements = {
                'totalWorkouts': response.total_workouts,
                'totalVolume': response.total_volume + ' kg',
                'weeklyWorkouts': response.workouts_this_week,
                'streak': response.streak + ' days'
            };

            for (const [id, value] of Object.entries(elements)) {
                const el = document.getElementById(id);
                if (el) {
                    el.textContent = value;
                }
            }
        }
    });
}

// Keyboard shortcuts
document.addEventListener('keydown', function(e) {
    // Only trigger if not in an input field
    if (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA' || e.target.tagName === 'SELECT') {
        return;
    }

    if (e.ctrlKey || e.metaKey) {
        switch(e.key) {
            case 'n':
                e.preventDefault();
                window.location.href = '/log_workout';
                break;
            case 'h':
                e.preventDefault();
                window.location.href = '/view_history';
                break;
            case 's':
                e.preventDefault();
                window.location.href = '/statistics';
                break;
            case 'd':
                e.preventDefault();
                window.location.href = '/';
                break;
            case 'e':
                e.preventDefault();
                exportData();
                break;
        }
    }
});

// Add hover effects to stat cards
document.addEventListener('DOMContentLoaded', function() {
    const statCards = document.querySelectorAll('.stat-card');
    statCards.forEach(card => {
        card.addEventListener('mouseenter', function() {
            this.style.transform = 'translateY(-8px)';
        });
        card.addEventListener('mouseleave', function() {
            this.style.transform = 'translateY(0)';
        });
    });
});

// Auto-refresh dashboard stats every 30 seconds
if (document.getElementById('totalWorkouts')) {
    loadDashboardStats();
    setInterval(loadDashboardStats, 30000);
}

// Console welcome message
console.log('%c🏋️ Gym Workout Tracker Ready!', 'font-size: 20px; font-weight: bold;');
console.log('%c💡 Shortcuts:', 'font-size: 14px;');
console.log('  Ctrl+N - Log Workout');
console.log('  Ctrl+H - View History');
console.log('  Ctrl+S - Statistics');
console.log('  Ctrl+D - Dashboard');
console.log('  Ctrl+E - Export Data');