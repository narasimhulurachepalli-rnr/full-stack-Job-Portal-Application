/* ==========================================
   Job Portal Shared Script (Fetch API & Auth)
   ========================================== */

const API_BASE_URL = 'http://127.0.0.1:8000';

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    setupNavbar();
    setupModals();
});

// Toast notification function
function showToast(message, type = 'info') {
    let container = document.getElementById('toast-container');
    if (!container) {
        container = document.createElement('div');
        container.id = 'toast-container';
        container.className = 'toast-container';
        document.body.appendChild(container);
    }

    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.innerHTML = `
        <span>${message}</span>
    `;
    container.appendChild(toast);

    // Remove toast after animation completes
    setTimeout(() => {
        toast.remove();
    }, 3000);
}

// Authentication management
function saveLoginSession(role, user) {
    localStorage.setItem('job_portal_role', role);
    localStorage.setItem('job_portal_user', JSON.stringify(user));
}

function getLoginSession() {
    const role = localStorage.getItem('job_portal_role');
    const userJson = localStorage.getItem('job_portal_user');
    return {
        role: role,
        user: userJson ? JSON.parse(userJson) : null
    };
}

function logout() {
    localStorage.removeItem('job_portal_role');
    localStorage.removeItem('job_portal_user');
    showToast('Logged out successfully', 'success');
    setTimeout(() => {
        window.location.href = 'index.html';
    }, 800);
}

// Dynamically render Nav links based on current session
function setupNavbar() {
    const navAuth = document.getElementById('nav-auth-buttons');
    const navLinks = document.getElementById('nav-menu-links');
    if (!navAuth || !navLinks) return;

    const { role, user } = getLoginSession();

    // Set menu links
    let linksHTML = `
        <li><a href="index.html" class="${isActivePage('index.html')}">Home</a></li>
        <li><a href="jobs.html" class="${isActivePage('jobs.html')}">Jobs</a></li>
        <li><a href="interviews.html" class="${isActivePage('interviews.html')}">Interviews</a></li>
        <li><a href="applications.html" class="${isActivePage('applications.html')}">Applications</a></li>
    `;

    if (role === 'candidate') {
        linksHTML += `<li><a href="candidate_dashboard.html" class="${isActivePage('candidate_dashboard.html')}">Candidate Dashboard</a></li>`;
    } else if (role === 'employer') {
        linksHTML += `<li><a href="employer_dashboard.html" class="${isActivePage('employer_dashboard.html')}">Employer Dashboard</a></li>`;
    } else if (role === 'admin') {
        linksHTML += `<li><a href="admin_dashboard.html" class="${isActivePage('admin_dashboard.html')}">Admin Dashboard</a></li>`;
    }
    navLinks.innerHTML = linksHTML;

    // Set auth buttons
    if (role && user) {
        let displayName = role === 'admin' ? 'Admin' : (user.full_name || user.company_name || 'User');
        navAuth.innerHTML = `
            <span style="color: var(--accent-hover); font-weight: 600;">Welcome, ${displayName}</span>
            <button class="btn btn-secondary" onclick="logout()">Logout</button>
        `;
    } else {
        navAuth.innerHTML = `
            <a href="login.html" class="btn btn-secondary">Login</a>
            <a href="register.html" class="btn btn-primary">Register</a>
        `;
    }
}

function isActivePage(pageName) {
    const path = window.location.pathname;
    return path.endsWith(pageName) ? 'active' : '';
}

// Modal handling logic
function setupModals() {
    const modalTriggers = document.querySelectorAll('[data-open-modal]');
    const closeTriggers = document.querySelectorAll('[data-close-modal]');
    const modals = document.querySelectorAll('.modal');

    modalTriggers.forEach(trigger => {
        trigger.addEventListener('click', () => {
            const targetId = trigger.getAttribute('data-open-modal');
            const targetModal = document.getElementById(targetId);
            if (targetModal) {
                targetModal.classList.add('open');
            }
        });
    });

    closeTriggers.forEach(trigger => {
        trigger.addEventListener('click', () => {
            const modal = trigger.closest('.modal');
            if (modal) {
                modal.classList.remove('open');
            }
        });
    });

    // Close on overlay click
    modals.forEach(modal => {
        modal.addEventListener('click', (e) => {
            if (e.target === modal) {
                modal.classList.remove('open');
            }
        });
    });
}

function openModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.classList.add('open');
    }
}

function closeModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.classList.remove('open');
    }
}

// Common Fetch function that handles headers and common errors
async function apiFetch(endpoint, options = {}) {
    const url = `${API_BASE_URL}${endpoint}`;
    
    // Add default headers if not uploading files (multipart)
    if (!(options.body instanceof FormData)) {
        options.headers = {
            'Content-Type': 'application/json',
            ...options.headers
        };
    }
    
    try {
        const response = await fetch(url, options);
        if (!response.ok) {
            // Read error detail if available
            let errMsg = 'Something went wrong';
            try {
                const data = await response.json();
                errMsg = data.error || data.detail || errMsg;
            } catch(e) {}
            throw new Error(errMsg);
        }
        return await response.json();
    } catch(err) {
        console.error(`Fetch error at ${endpoint}:`, err);
        throw err;
    }
}
