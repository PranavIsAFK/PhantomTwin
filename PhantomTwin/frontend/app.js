const API_BASE = 'http://127.0.0.1:8001';

let currentPersonas = [];

document.addEventListener('DOMContentLoaded', () => {
    const personaSelect = document.getElementById('persona-select');
    if (personaSelect) {
        personaSelect.addEventListener('change', function () {
            const personaId = parseInt(this.value, 10);
            const persona = currentPersonas.find(p => p.id === personaId);
            if (persona) {
                displayPersona(persona);
                updateDashboard(persona.id, null);
            }
        });
    }

    const jumpButton = document.getElementById('jump-dashboard');
    if (jumpButton) {
        jumpButton.addEventListener('click', () => {
            const dashboard = document.getElementById('dashboard');
            if (dashboard) {
                dashboard.scrollIntoView({ behavior: 'smooth' });
            }
        });
    }

    loadPersonas();
});

const generateButton = document.getElementById('generate-persona');
if (generateButton) {
    generateButton.addEventListener('click', handleGeneratePersona);
}

const sendMessageButton = document.getElementById('send-message');
if (sendMessageButton) {
    sendMessageButton.addEventListener('click', sendMessage);
}

const attackerInput = document.getElementById('attacker-message');
if (attackerInput) {
    attackerInput.addEventListener('keypress', (event) => {
        if (event.key === 'Enter' && !event.shiftKey) {
            event.preventDefault();
            sendMessage();
        }
    });
}

async function loadPersonas() {
    const select = document.getElementById('persona-select');
    try {
        const response = await fetch(`${API_BASE}/personas`);
        if (!response.ok) throw new Error('Failed to load personas');

        const personas = await response.json();
        currentPersonas = personas;
        updateStat('hero-persona-count', personas.length);

        if (!select) return;
        select.innerHTML = '';

        if (personas.length === 0) {
            select.innerHTML = '<option disabled>No personas yet - generate one to begin.</option>';
            clearPersonaDetails();
            return;
        }

        personas.forEach(p => {
            const option = document.createElement('option');
            option.value = p.id;
            option.textContent = p.name;
            select.appendChild(option);
        });

        select.selectedIndex = 0;
        const firstPersona = personas[0];
        displayPersona(firstPersona);
        await updateDashboard(firstPersona.id, null);
    } catch (error) {
        console.error('Error loading personas:', error);
        if (select) {
            select.innerHTML = '<option>Error loading personas</option>';
        }
        updateStat('hero-persona-count', 0);
        clearPersonaDetails();
    }
}

function clearPersonaDetails() {
    const details = document.getElementById('persona-details');
    if (details) {
        details.innerHTML = '<p class="muted-text">Generate a persona to explore the PhantomTwin workflow.</p>';
    }
    setHeroPreview(null);
}

function displayPersona(persona) {
    const details = document.getElementById('persona-details');
    if (!details || !persona) return;
    details.innerHTML = `
        <div class="persona-card">
            <h3>${escapeHtml(persona.name)}</h3>
            <p><strong>Email:</strong> ${escapeHtml(persona.email)}</p>
            <p><strong>Traits:</strong> ${escapeHtml(persona.traits)}</p>
            <p><strong>Style:</strong> ${escapeHtml(persona.style)}</p>
            <p><strong>Background:</strong></p>
            <p>${escapeHtml(persona.background)}</p>
        </div>`;
    setHeroPreview(persona);
}

function setHeroPreview(persona) {
    const previewName = document.getElementById('preview-name');
    const previewEmail = document.getElementById('preview-email');
    const previewTraits = document.getElementById('preview-traits');
    const previewStyle = document.getElementById('preview-style');
    const previewBackground = document.getElementById('preview-background');

    if (!persona) {
        if (previewName) previewName.textContent = 'TBD';
        if (previewEmail) previewEmail.textContent = 'TBD';
        if (previewTraits) previewTraits.textContent = 'TBD';
        if (previewStyle) previewStyle.textContent = 'TBD';
        if (previewBackground) previewBackground.textContent = 'Generate a persona to bring the card to life.';
        return;
    }

    if (previewName) previewName.textContent = persona.name;
    if (previewEmail) previewEmail.textContent = persona.email;
    if (previewTraits) previewTraits.textContent = persona.traits;
    if (previewStyle) previewStyle.textContent = persona.style;
    if (previewBackground) previewBackground.textContent = persona.background;
}

async function handleGeneratePersona() {
    const button = document.getElementById('generate-persona');
    if (!button) return;
    button.disabled = true;
    button.textContent = 'Generating...';

    try {
        const response = await fetch(`${API_BASE}/generate_persona`, { method: 'POST' });
        if (!response.ok) {
            const errorText = await response.text();
            throw new Error(errorText || 'Failed to generate persona');
        }

        const persona = await response.json();
        await loadPersonas();

        const select = document.getElementById('persona-select');
        if (select && persona.persona_id) {
            select.value = persona.persona_id;
        }

        displayPersona(persona);
    } catch (error) {
        console.error('Error generating persona:', error);
        alert(`Failed to generate persona: ${error.message}`);
    } finally {
        button.disabled = false;
        button.textContent = 'Generate a Persona';
    }
}

async function sendMessage() {
    const personaSelect = document.getElementById('persona-select');
    const personaId = personaSelect ? parseInt(personaSelect.value, 10) : null;
    const messageField = document.getElementById('attacker-message');
    const message = messageField ? messageField.value.trim() : '';

    if (!personaId || !message) {
        alert('Select a persona and enter a message');
        return;
    }

    const sendButton = document.getElementById('send-message');
    if (sendButton) {
        sendButton.disabled = true;
        sendButton.textContent = 'Sending...';
    }

    if (messageField) {
        messageField.value = '';
    }

    try {
        const response = await fetch(`${API_BASE}/interact`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                persona_id: personaId,
                message: message
            })
        });

        if (!response.ok) {
            const errorData = await response.json().catch(() => null);
            const detail = errorData?.detail || 'Failed to send message';
            throw new Error(detail);
        }

        const data = await response.json();
        displayResponse(data.ai_response, data.analysis);
        await updateDashboard(personaId, data.analysis);
    } catch (error) {
        console.error('Error sending message:', error);
        alert(`Error: ${error.message}`);
    } finally {
        if (sendButton) {
            sendButton.disabled = false;
            sendButton.textContent = 'Send Message';
        }
    }
}

function displayResponse(aiResponse, analysis) {
    const responseDisplay = document.getElementById('response-display');
    if (!responseDisplay) return;

    const riskColors = {
        Safe: '#16a34a',
        Low: '#4ade80',
        Medium: '#facc15',
        High: '#f97316',
        Critical: '#dc2626'
    };

    const risk = (analysis && analysis.risk) || 'Unknown';
    const riskColor = riskColors[risk] || '#9e9e9e';

    responseDisplay.innerHTML = `
        <div class="ai-response">
            <p><strong>AI Response:</strong></p>
            <div class="response-text">${escapeHtml(aiResponse)}</div>
            <div class="threat-indicator" style="border-left: 4px solid ${riskColor};">
                <strong>Risk Level:</strong> <span style="color: ${riskColor}; font-weight: bold;">${risk}</span>
                (Score: ${(analysis && analysis.score !== undefined) ? analysis.score : 'N/A'}/10)
            </div>
        </div>`;
}

async function updateDashboard(personaId, latestAnalysis) {
    try {
        const logResponse = await fetch(`${API_BASE}/conversations/${personaId}`);
        if (!logResponse.ok) throw new Error('Failed to load conversation log');

        const logs = await logResponse.json();
        const logDiv = document.getElementById('conversation-log');
        if (logDiv) {
            if (logs.length === 0) {
                logDiv.innerHTML = '<p>No conversations yet.</p>';
            } else {
                const recentLogs = logs.slice(-10).reverse();
                logDiv.innerHTML = recentLogs.map(log => `
                    <div class="log-entry">
                        <small>${formatTimestamp(log.timestamp)}</small>
                        <p><strong>Attacker:</strong> ${escapeHtml(log.attacker)}</p>
                        <p><strong>AI:</strong> ${escapeHtml(log.ai)}</p>
                    </div>`).join('');
            }
        }

        updateStat('hero-convo-count', logs.length);
        displayThreatAnalysis(latestAnalysis);
    } catch (error) {
        console.error('Error updating dashboard:', error);
        updateStat('hero-convo-count', 0);
    }
}

function displayThreatAnalysis(analysis) {
    const analysisDiv = document.getElementById('threat-analysis');
    if (!analysisDiv) return;

    if (!analysis) {
        analysisDiv.innerHTML = '<p>No analysis yet. Send a message to see threat scoring.</p>';
        updateStat('hero-threat-score', 'N/A');
        return;
    }

    const threats = Array.isArray(analysis.threats) ? analysis.threats : [];
    const categories = Array.isArray(analysis.categories) ? analysis.categories : [];
    const threatItems = threats.length
        ? threats.map(t => `<li>${escapeHtml(t)}</li>`).join('')
        : '<li>No specific threats detected</li>';

    const categoriesList = categories.length
        ? categories.map(cat => escapeHtml(cat.replace(/_/g, ' '))).join(', ')
        : 'None identified';

    const rawRisk = (analysis.risk || 'Unknown').trim();
    const riskClass = rawRisk.toLowerCase().replace(/[^a-z]/g, '-');
    const riskText = escapeHtml(rawRisk);

    analysisDiv.innerHTML = `
        <div class="analysis-card">
            <h4>Threat Analysis</h4>
            <p><strong>Risk Level:</strong> <span class="risk-${riskClass}">${riskText}</span></p>
            <p><strong>Threat Score:</strong> ${(analysis.score !== undefined) ? analysis.score : 'N/A'}/10</p>
            <p><strong>Confidence:</strong> ${escapeHtml(analysis.confidence || 'unknown')}</p>
            <p><strong>Categories:</strong> ${categoriesList}</p>
            <p><strong>Threats Detected:</strong></p>
            <ul class="threat-list">${threatItems}</ul>
        </div>`;
    updateStat('hero-threat-score', (analysis.score !== undefined) ? analysis.score : 'N/A');
}

function updateStat(elementId, value) {
    const element = document.getElementById(elementId);
    if (element) {
        element.textContent = value;
    }
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function formatTimestamp(timestamp) {
    try {
        const date = new Date(timestamp);
        return date.toLocaleString();
    } catch (e) {
        return timestamp;
    }
}
