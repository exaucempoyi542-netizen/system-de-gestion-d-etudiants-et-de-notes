/**
 * Utilitaires JavaScript globaux pour gérer les appels vers l'API
 */

// Formatage de la date en français
function formatDate(dateString) {
    if (!dateString) return '';
    const options = { year: 'numeric', month: 'long', day: 'numeric' };
    return new Date(dateString).toLocaleDateString('fr-FR', options);
}

// Fonction de notification globale (Toast) - SaaS Minimalist Style
function showToast(message, type = 'success') {
    const container = document.getElementById('toast-container') || createToastContainer();

    const toast = document.createElement('div');
    toast.className = `toast ${type}`;

    // Style SaaS Minimal (Material Symbols)
    let icon = 'info';
    let color = '#3b82f6';
    if (type === 'success') { icon = 'check_circle'; color = '#10b981'; }
    if (type === 'error') { icon = 'error'; color = '#ef4444'; }
    if (type === 'warning') { icon = 'warning'; color = '#f59e0b'; }

    toast.innerHTML = `
        <span class="material-symbols-outlined" style="color:${color}; font-size: 1.25rem;">${icon}</span>
        <div style="flex:1;">
            <p style="font-size: 0.815rem; font-weight: 500; color: #1e293b; margin:0;">${message}</p>
        </div>
    `;

    container.appendChild(toast);

    // Disparition auto
    setTimeout(() => {
        toast.style.opacity = '0';
        toast.style.transform = 'translateY(10px)';
        toast.style.transition = 'all 0.3s ease';
        setTimeout(() => toast.remove(), 300);
    }, 4000);
}

function createToastContainer() {
    const container = document.createElement('div');
    container.id = 'toast-container';
    document.body.appendChild(container);
    return container;
}

async function request(url, method = 'GET', data = null) {
    const options = {
        method,
        headers: { 'Content-Type': 'application/json' }
    };
    if (data) options.body = JSON.stringify(data);

    try {
        const response = await fetch(url, options);
        const result = await response.json();

        if (!response.ok) {
            let errorMsg = "Une erreur est survenue";
            if (result) {
                errorMsg = result.error || result.erreur || errorMsg;
                if (result.details) {
                    errorMsg = result.details.map(d => `${d.msg} (${d.loc[0]})`).join(', ');
                }
            }
            throw new Error(errorMsg);
        }
        return result;
    } catch (error) {
        showToast(error.message, 'error');
        throw error;
    }
}

// Intercepteur asynchrone pour les envois de formulaires POST
async function postData(url, data) {
    return request(url, 'POST', data);
}

// Helper pour capturer un formulaire et l'envoyer via fetch JSON
function handleFormSubmit(formId, submitUrl, onSuccess, method = 'POST') {
    const form = document.getElementById(formId);
    if (!form) return;

    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        const submitBtn = form.querySelector('button[type="submit"]');
        const originalText = submitBtn.innerHTML;

        // État de chargement
        submitBtn.disabled = true;
        submitBtn.innerHTML = 'Traitement...';

        try {
            const formData = new FormData(form);
            const data = Object.fromEntries(formData.entries());

            // Formatage de types spécifiques
            if (data.credits) data.credits = parseInt(data.credits);
            if (data.places_max) data.places_max = parseInt(data.places_max);
            if (data.valeur) data.valeur = parseFloat(data.valeur);

            await request(submitUrl, method, data);

            showToast('Action réussie !', 'success');
            if (method === 'POST') form.reset();

            if (onSuccess) onSuccess();

        } catch (err) {
            console.error(err);
        } finally {
            submitBtn.disabled = false;
            submitBtn.innerHTML = originalText;
        }
    });
}

// --- Modals logic ---
function openModal(modalId) {
    document.getElementById(modalId).style.display = 'flex';
}

function closeModal(modalId) {
    document.getElementById(modalId).style.display = 'none';
}
