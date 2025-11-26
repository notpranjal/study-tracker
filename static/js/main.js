// Main JavaScript for Smart Study Planner

document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // Initialize chatbot
    initChatbot();
});

// Chatbot functionality
function initChatbot() {
    const chatbotToggle = document.getElementById('chatbotToggle');
    const chatbotWindow = document.getElementById('chatbotWindow');
    const chatbotClose = document.getElementById('chatbotClose');
    const chatbotForm = document.getElementById('chatbotForm');
    const chatbotInput = document.getElementById('chatbotInput');
    const chatbotBody = document.getElementById('chatbotBody');

    if (!chatbotToggle || !chatbotWindow) return;

    // Toggle chatbot window
    chatbotToggle.addEventListener('click', function() {
        if (chatbotWindow.style.display === 'none' || chatbotWindow.style.display === '') {
            chatbotWindow.style.display = 'flex';
        } else {
            chatbotWindow.style.display = 'none';
        }
    });

    // Close chatbot
    if (chatbotClose) {
        chatbotClose.addEventListener('click', function() {
            chatbotWindow.style.display = 'none';
        });
    }

    // Send message
    if (chatbotForm) {
        chatbotForm.addEventListener('submit', async function(e) {
            e.preventDefault();
            
            const message = chatbotInput.value.trim();
            if (!message) return;

            // Display user message
            addChatbotMessage(message, 'user');
            chatbotInput.value = '';

            // Show loading
            const loadingMsg = addChatbotMessage('Thinking...', 'bot');
            
            try {
                const response = await fetch('/chatbot', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({ message: message })
                });

                const data = await response.json();
                
                // Remove loading message
                loadingMsg.remove();
                
                // Display bot response
                addChatbotMessage(data.response, 'bot');
            } catch (error) {
                loadingMsg.remove();
                addChatbotMessage('Sorry, I encountered an error. Please try again.', 'bot');
            }
        });
    }
}

function addChatbotMessage(text, type) {
    const chatbotBody = document.getElementById('chatbotBody');
    if (!chatbotBody) return null;

    const messageDiv = document.createElement('div');
    messageDiv.className = `chatbot-message ${type} fade-in`;
    messageDiv.textContent = text;
    
    chatbotBody.appendChild(messageDiv);
    chatbotBody.scrollTop = chatbotBody.scrollHeight;
    
    return messageDiv;
}

// Utility function for making API requests
async function apiRequest(url, options = {}) {
    try {
        const response = await fetch(url, {
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            },
            ...options
        });
        
        return await response.json();
    } catch (error) {
        console.error('API request failed:', error);
        throw error;
    }
}

// Format date helper
function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'long',
        day: 'numeric'
    });
}

// Format time helper
function formatTime(dateString) {
    const date = new Date(dateString);
    return date.toLocaleTimeString('en-US', {
        hour: '2-digit',
        minute: '2-digit'
    });
}

// -----------------------------
// Reminder notifications
// -----------------------------
const REMINDER_POLL_INTERVAL_MS = 60 * 1000; // 60 seconds
const NOTIFIED_KEY = 'notified_reminder_ids';

function getNotifiedIds() {
    try {
        const raw = localStorage.getItem(NOTIFIED_KEY);
        return raw ? JSON.parse(raw) : [];
    } catch (e) {
        return [];
    }
}

function addNotifiedId(id) {
    try {
        const ids = getNotifiedIds();
        if (!ids.includes(id)) {
            ids.push(id);
            localStorage.setItem(NOTIFIED_KEY, JSON.stringify(ids));
        }
    } catch (e) {
        console.error('Could not persist notified id', e);
    }
}

function escapeHtml(unsafe) {
    return String(unsafe)
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;')
        .replace(/'/g, '&#039;');
}

function showToastForSession(s) {
    const container = document.getElementById('toastContainer');
    if (!container) return;

    const title = escapeHtml(s.subject_name || s.subject || 'Reminder');
    const topic = escapeHtml(s.topic_name || s.topic || 'Topic');
    const time = s.scheduled_time ? formatTime(s.scheduled_time) : '';
    const duration = s.duration || 0;

    const toastEl = document.createElement('div');
    toastEl.className = 'toast shadow';
    toastEl.setAttribute('role', 'alert');
    toastEl.setAttribute('aria-live', 'assertive');
    toastEl.setAttribute('aria-atomic', 'true');
    toastEl.style.minWidth = '280px';

    toastEl.innerHTML = `
        <div class="toast-header">
            <strong class="me-auto">${title}</strong>
            <small class="text-muted ms-2">${time}</small>
            <button type="button" class="btn-close ms-2 mb-1" data-bs-dismiss="toast" aria-label="Close"></button>
        </div>
        <div class="toast-body">
            <div><strong>Topic:</strong> ${topic}</div>
            <div><strong>Duration:</strong> ${duration}h</div>
        </div>
    `;

    container.appendChild(toastEl);
    const toast = new bootstrap.Toast(toastEl, { delay: 15000 });
    toast.show();

    toastEl.addEventListener('hidden.bs.toast', function () {
        toastEl.remove();
    });
}

async function checkReminders() {
    try {
        const data = await apiRequest('/api/upcoming_reminders');
        if (!data || !data.sessions) return;

        const sessions = data.sessions;
        const notified = getNotifiedIds();

        sessions.forEach(s => {
            // Use numeric id if possible
            const id = s.id;
            if (id == null) return;
            if (!notified.includes(id)) {
                showToastForSession(s);
                addNotifiedId(id);
            }
        });
    } catch (e) {
        console.error('Failed to fetch reminders', e);
    }
}

// Start polling for reminders once DOM loaded
document.addEventListener('DOMContentLoaded', function () {
    // Run an initial check after a short delay to allow page to load
    setTimeout(checkReminders, 1000);
    // Then poll regularly
    setInterval(checkReminders, REMINDER_POLL_INTERVAL_MS);
});


