/**
 * Phone Number Lookup — Frontend Logic
 * Handles search, API calls, and result rendering.
 */

const searchForm = document.getElementById('searchForm');
const searchInput = document.getElementById('searchInput');
const searchBtn = document.getElementById('searchBtn');
const resultCard = document.getElementById('resultCard');
const errorCard = document.getElementById('errorCard');

// ── Result field elements ──
const resNumber = document.getElementById('resNumber');
const resCountry = document.getElementById('resCountry');
const resName = document.getElementById('resName');
const resCarrier = document.getElementById('resCarrier');
const resLocation = document.getElementById('resLocation');
const resTimezone = document.getElementById('resTimezone');
const errorText = document.getElementById('errorText');

// ── Auto-format input ──
searchInput.addEventListener('input', () => {
    // Remove non-digit/+ chars for visual feedback
    let val = searchInput.value;
    // Allow digits, +, spaces, dashes
    val = val.replace(/[^0-9+ \-]/g, '');
    searchInput.value = val;
});

// ── Enter key support ──
searchInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') {
        e.preventDefault();
        searchForm.dispatchEvent(new Event('submit'));
    }
});

// ── Form submit ──
searchForm.addEventListener('submit', async (e) => {
    e.preventDefault();

    const number = searchInput.value.trim();
    if (!number) {
        showError('Please enter a phone number.');
        return;
    }

    // Hide previous results
    hideResults();

    // Set loading state
    searchBtn.classList.add('loading');
    searchBtn.disabled = true;

    try {
        const response = await fetch('/api/lookup', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ number }),
        });

        const json = await response.json();

        if (!response.ok || json.error) {
            showError(json.error || 'Something went wrong. Please try again.');
            return;
        }

        showResult(json.data);
    } catch (err) {
        showError('Network error. Please check your connection and try again.');
    } finally {
        searchBtn.classList.remove('loading');
        searchBtn.disabled = false;
    }
});

// ── Show result card ──
function showResult(data) {
    hideResults();

    resNumber.textContent = data.formatted_number || '—';
    resCountry.textContent = `${data.country}  (${data.country_code})`;
    resName.textContent = data.registered_name || 'N/A';
    resCarrier.textContent = data.carrier || 'Unknown';
    resLocation.textContent = data.location || 'Unknown';
    resTimezone.textContent = data.timezone || 'Unknown';

    // Re-trigger row animations
    const rows = resultCard.querySelectorAll('.result-row');
    rows.forEach((row) => {
        row.style.animation = 'none';
        row.offsetHeight; // trigger reflow
        row.style.animation = '';
    });

    resultCard.classList.add('visible');

    // Smooth scroll to result
    setTimeout(() => {
        resultCard.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    }, 100);
}

// ── Show error card ──
function showError(message) {
    hideResults();
    errorText.textContent = message;

    // Re-trigger shake animation
    errorCard.style.animation = 'none';
    errorCard.offsetHeight;
    errorCard.style.animation = '';

    errorCard.classList.add('visible');
}

// ── Hide all result/error cards ──
function hideResults() {
    resultCard.classList.remove('visible');
    errorCard.classList.remove('visible');
}
