/**
 * results.js
 * Handles fetching search results from the FastAPI backend.
 * Renders result cards with staggered animations.
 */

document.addEventListener('DOMContentLoaded', () => {
    const urlParams = new URLSearchParams(window.location.search);
    const query = urlParams.get('q');
    
    const resultsContainer = document.getElementById('results-container');
    const resultsCount = document.getElementById('results-count');
    const loadingSpinner = document.getElementById('loading-spinner');
    const noResults = document.getElementById('no-results');
    const errorContainer = document.getElementById('error-container');

    if (!query) {
        resultsCount.innerText = "Please enter a search query.";
        return;
    }

    fetchResults(query);

    async function fetchResults(q) {
        // Show spinner, hide others
        loadingSpinner.style.display = 'flex';
        noResults.style.display = 'none';
        errorContainer.style.display = 'none';
        resultsContainer.innerHTML = '';
        resultsCount.innerText = '';

        try {
            // URL must be exactly http://localhost:5000/search?q=...
            const response = await fetch(`http://localhost:5000/search?q=${encodeURIComponent(q)}`);
            
            if (!response.ok) {
                if (response.status === 503) {
                    throw new Error("Hive server is currently unavailable. Please check backend connection.");
                }
                throw new Error(`Server responded with ${response.status}`);
            }

            const data = await response.json();
            renderResults(data);

        } catch (error) {
            console.error("Fetch error:", error);
            errorContainer.innerText = `Error: ${error.message}`;
            errorContainer.style.display = 'block';
        } finally {
            loadingSpinner.style.display = 'none';
        }
    }

    function renderResults(results) {
        if (!results || results.length === 0) {
            noResults.style.display = 'flex';
            resultsCount.innerText = "About 0 results";
            return;
        }

        resultsCount.innerText = `About ${results.length} results`;

        results.forEach((item, index) => {
            const card = document.createElement('div');
            card.className = 'result-card';
            
            // Format URL to show as a clickable link
            const displayUrl = item.url.startsWith('http') ? item.url : `https://${item.url}`;

            card.innerHTML = `
                <div class="card-body">
                    <a href="${displayUrl}" target="_blank" class="card-url">${item.url}</a>
                    <p class="card-snippet">${item.snippet || 'No preview available for this page.'}</p>
                </div>
                <div class="freq-badge">found ${item.frequency} times</div>
            `;

            resultsContainer.appendChild(card);

            // Staggered fade-in animation
            setTimeout(() => {
                card.classList.add('visible');
            }, index * 80);
        });
    }
});
