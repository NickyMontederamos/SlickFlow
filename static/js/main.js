// SlickFlow - main.js

document.addEventListener('DOMContentLoaded', () => {
    // Auto-dismiss alerts
    document.querySelectorAll('.alert').forEach(alert => {
        setTimeout(() => {
            alert.style.transition = 'opacity 0.5s';
            alert.style.opacity = '0';
            setTimeout(() => alert.remove(), 500);
        }, 4000);
    });

    // Set today's date as default for due date inputs
    const dateInputs = document.querySelectorAll('input[type="date"]');
    const today = new Date().toISOString().split('T')[0];
    dateInputs.forEach(input => { if (!input.value) input.value = today; });

    // Confirm before status change on tasks
    document.querySelectorAll('.task-status-select').forEach(select => {
        select.addEventListener('change', function() {
            if (!confirm(`Change status to "${this.value}"?`)) {
                this.value = this.dataset.original;
            } else {
                this.form.submit();
            }
        });
        select.dataset.original = select.value;
    });
});
