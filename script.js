async function fetchRecommendations() {
    const query = document.getElementById('userQuery').value.trim();
    const resultsArea = document.getElementById('resultsArea');
    const emptyState = document.getElementById('emptyState');
    const searchBtn = document.getElementById('searchBtn');
    const loader = document.getElementById('loader');

    if (!query) return;

    // Loading State
    searchBtn.disabled = true;
    loader.classList.remove('hidden');
    
    try {
        const response = await fetch('/recommend', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ query: query })
        });

        const data = await response.json();
        
        // Clear previous results
        resultsArea.innerHTML = '';
        
        if (data.recommended_assessments && data.recommended_assessments.length > 0) {
            emptyState.classList.add('hidden');
            resultsArea.classList.remove('hidden');

            data.recommended_assessments.forEach(item => {
                // Generate Tags HTML
                const typeTags = item.test_type.map(t => 
                    `<span class="badge purple">${t}</span>`
                ).join('');

                // Create Card HTML
                const card = document.createElement('div');
                card.className = 'card';
                card.innerHTML = `
                    <div class="card-header">
                        <h3>${item.name}</h3>
                    </div>
                    <div class="meta-row">
                        <span class="badge blue">${item.duration} MINS</span>
                        <span class="badge green">ADAPTIVE: ${item.adaptive_support}</span>
                        ${typeTags}
                    </div>
                    <p class="card-desc">${item.description}</p>
                    <a href="${item.url}" target="_blank" class="view-btn">View Assessment Details</a>
                `;
                resultsArea.appendChild(card);
            });
        } else {
            resultsArea.classList.add('hidden');
            emptyState.classList.remove('hidden');
            emptyState.innerHTML = '<p>No matching assessments found.</p>';
        }

    } catch (error) {
        console.error(error);
        alert('Error fetching data');
    } finally {
        searchBtn.disabled = false;
        loader.classList.add('hidden');
    }
}