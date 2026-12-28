const API_BASE = "http://localhost:8000/api";

// Tab switching
document.querySelectorAll('.tab-btn').forEach(btn => {
  btn.addEventListener('click', () => {
    document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
    document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
    btn.classList.add('active');
    document.getElementById(`${btn.dataset.tab}-tab`).classList.add('active');
  });
});

// Check backend health on load
async function checkHealth() {
  try {
    const res = await fetch("http://localhost:8000/health");
    if (res.ok) {
      document.getElementById('status-indicator').className = 'online';
    } else {
      document.getElementById('status-indicator').className = 'offline';
    }
  } catch (e) {
    document.getElementById('status-indicator').className = 'offline';
  }
}
setInterval(checkHealth, 5000);
checkHealth();

// Capture DOM
document.getElementById('capture-dom-btn').addEventListener('click', async () => {
  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
  if (!tab) return;

  chrome.scripting.executeScript({
    target: { tabId: tab.id },
    func: () => document.documentElement.outerHTML
  }, (results) => {
    if (results && results[0]) {
      document.getElementById('audit-input').value = `[URL: ${tab.url}]\n\n` + results[0].result;
    }
  });
});

// Run Audit
document.getElementById('run-audit-btn').addEventListener('click', async () => {
  const content = document.getElementById('audit-input').value.trim();
  const model = document.getElementById('audit-model').value.trim();
  const outputBox = document.getElementById('audit-output');

  if (!content) {
    outputBox.textContent = "Error: Content is empty.";
    return;
  }

  outputBox.textContent = "Analyzing with Ollama...";

  try {
    const res = await fetch(`${API_BASE}/audit`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ source_type: "snippet", content, model })
    });
    const data = await res.json();
    if (data.status === 'success') {
      outputBox.textContent = data.analysis;
    } else {
      outputBox.textContent = "Error during analysis.";
    }
  } catch (e) {
    outputBox.textContent = `Failed to connect to local backend: ${e.message}`;
  }
});

// Generate Report
document.getElementById('run-report-btn').addEventListener('click', async () => {
  const raw_notes = document.getElementById('report-input').value.trim();
  const model = document.getElementById('audit-model').value.trim();
  const outputBox = document.getElementById('report-output');

  if (!raw_notes) {
    outputBox.textContent = "Error: Raw notes are empty.";
  }

  outputBox.textContent = "Synthesizing report...";

  try {
    const res = await fetch(`${API_BASE}/report`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ raw_notes, model })
    });
    const data = await res.json();
    if (data.status === 'success') {
      outputBox.textContent = data.report;
    } else {
      outputBox.textContent = "Error generating report.";
    }
  } catch (e) {
    outputBox.textContent = `Failed to connect to local backend: ${e.message}`;
  }
});
