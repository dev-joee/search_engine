/**
 * common.js
 * Contains shared logic for search bar, voice recognition, and navigation.
 * Handles the English interface and localStorage persistence.
 */

document.addEventListener('DOMContentLoaded', () => {
    const searchInput = document.getElementById('search-input');
    const clearBtn = document.getElementById('clear-btn');
    const micBtn = document.getElementById('mic-btn');
    const searchIconBtn = document.getElementById('search-icon-btn');
    const homeSearchBtn = document.getElementById('home-search-btn');
    const headerSearchBtn = document.getElementById('header-search-btn');

    // Load last search from localStorage on home page
    if (window.location.pathname.endsWith('index.html') || window.location.pathname === '/') {
        const lastSearch = localStorage.getItem('lastSearch');
        if (lastSearch && searchInput) {
            searchInput.value = lastSearch;
            toggleClearButton(lastSearch);
        }
    }

    // Pre-fill search input from URL params on results page
    const urlParams = new URLSearchParams(window.location.search);
    const query = urlParams.get('q');
    if (query && searchInput) {
        searchInput.value = query;
        toggleClearButton(query);
    }

    // Toggle clear button visibility based on input
    function toggleClearButton(val) {
        if (!clearBtn) return;
        if (val.length > 0) {
            clearBtn.classList.add('visible');
        } else {
            clearBtn.classList.remove('visible');
        }
    }

    if (searchInput) {
        searchInput.addEventListener('input', (e) => {
            toggleClearButton(e.target.value);
        });

        // Handle Enter key
        searchInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                e.preventDefault();
                performSearch(searchInput.value);
            }
        });
    }

    if (clearBtn) {
        clearBtn.addEventListener('click', () => {
            searchInput.value = '';
            searchInput.focus();
            toggleClearButton('');
        });
    }

    // Search action
    function performSearch(query) {
        const trimmedQuery = query.trim();
        if (trimmedQuery) {
            localStorage.setItem('lastSearch', trimmedQuery);
            window.location.href = `results.html?q=${encodeURIComponent(trimmedQuery)}`;
        }
    }

    // Click handlers for search buttons
    [searchIconBtn, homeSearchBtn, headerSearchBtn].forEach(btn => {
        if (btn) {
            btn.addEventListener('click', (e) => {
                e.preventDefault();
                performSearch(searchInput.value);
            });
        }
    });
    // I'm Feeling Lucky button
    const luckyBtn = document.getElementById('lucky-btn');
    if (luckyBtn) {
        luckyBtn.addEventListener('click', async () => {
            const query = searchInput.value.trim();
            if (!query) return;

            try {
                const res = await fetch(
                    "http://localhost:5000/search?q=" + encodeURIComponent(query)
                );
                const data = await res.json();

                if (data.length > 0) {
                    // روح على أول نتيجة مباشرةً
                    let url = data[0].url;
                    if (!url.startsWith('http')) {
                        url = 'https://' + url;
                    }
                    window.location.href = url;
                } else {
                    // لو مفيش نتايج روح لصفحة النتائج
                    performSearch(query);
                }
            } catch (err) {
                console.error("Lucky search error:", err);
                performSearch(query);
            }
        });
    }
    // Voice Search using Web Speech API
    if (micBtn) {
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;

        if (SpeechRecognition) {
            const recognition = new SpeechRecognition();
            recognition.continuous = false;
            recognition.lang = 'en-US';
            recognition.interimResults = false;
            recognition.maxAlternatives = 1;

            micBtn.addEventListener('click', () => {
                try {
                    recognition.start();
                    micBtn.classList.add('recording');
                } catch (e) {
                    console.error("Speech recognition already started or error:", e);
                }
            });

            recognition.onresult = (event) => {
                const transcript = event.results[0][0].transcript;
                searchInput.value = transcript;
                toggleClearButton(transcript);
                micBtn.classList.remove('recording');
                // Auto search after voice command
                setTimeout(() => performSearch(transcript), 500);
            };

            recognition.onspeechend = () => {
                recognition.stop();
                micBtn.classList.remove('recording');
            };

            recognition.onerror = (event) => {
                console.error("Speech recognition error:", event.error);
                micBtn.classList.remove('recording');
            };
        } else {
            micBtn.style.display = 'none'; // Hide if not supported
            console.warn("Speech recognition not supported in this browser.");
        }
    }
});
