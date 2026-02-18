document.addEventListener('DOMContentLoaded', function() {
    const toggleButton = document.getElementById('theme-toggle');
    const body = document.body;
    const createExamForm = document.getElementById('create-exam-form');
    const confirmForm = document.getElementById('confirm-form');

    // Initial theme check (should already be set by server via session)
    if (body.classList.contains('dark-mode')) {
        toggleButton.textContent = 'Switch to Light Mode';
    } else {
        toggleButton.textContent = 'Switch to Dark Mode';
    }

    // Theme toggle event
    toggleButton.addEventListener('click', function() {
        const isDarkMode = body.classList.toggle('dark-mode');
        const newTheme = isDarkMode ? 'dark' : 'light';
        
        // Update button text
        toggleButton.textContent = isDarkMode ? 'Switch to Light Mode' : 'Switch to Dark Mode';

        // Send theme preference to server
        fetch('/set_theme', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ theme: newTheme }),
        })
        .then(response => response.json())
        .then(data => {
            if (data.status !== 'success') {
                console.error('Failed to save theme:', data.message);
                // Revert toggle if server fails
                body.classList.toggle('dark-mode');
                toggleButton.textContent = isDarkMode ? 'Switch to Dark Mode' : 'Switch to Light Mode';
            }
        })
        .catch(error => {
            console.error('Error:', error);
            // Revert toggle on error
            body.classList.toggle('dark-mode');
            toggleButton.textContent = isDarkMode ? 'Switch to Dark Mode' : 'Switch to Light Mode';
        });
    });

    // Form confirmation for create exam
    if (createExamForm) {
        createExamForm.addEventListener('submit', function(event) {
            const confirmed = confirm('Are you sure you want to create this exam?');
            if (!confirmed) {
                event.preventDefault();
            }
        });
    }

    // Form confirmation for confirm exam (if exists)
    if (confirmForm) {
        confirmForm.addEventListener('submit', function(event) {
            const confirmed = confirm('Are you sure you want to confirm this exam?');
            if (!confirmed) {
                event.preventDefault();
            }
        });
    }
});