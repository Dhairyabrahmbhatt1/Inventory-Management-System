// static/js/main.js
// Auto-dismiss alerts
document.querySelectorAll('.alert').forEach(alert => {
    setTimeout(() => alert.style.opacity = '0', 4000);
    setTimeout(() => alert.remove(), 4400);
});