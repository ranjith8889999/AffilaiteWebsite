/**
 * Product Comparison Handler
 * Handles product search and comparison in the chat interface
 */

class ProductComparisonHandler {
    constructor() {
        this.sessionId = this.generateSessionId();
        this.currentResults = [];
        this.init();
    }

    init() {
        console.log('🔧 Product Comparison Handler initialized');
        this.setupEventListeners();
    }

    generateSessionId() {
        return 'compare_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
    }

    setupEventListeners() {
        // Listen for form submissions in compare mode
        const form = document.getElementById('dealshubForm');
        const conversationForm = document.getElementById('conversationForm');

        if (form) {
            form.addEventListener('submit', (e) => {
                if (window.chatModeSelector && window.chatModeSelector.getCurrentMode() === 'compare') {
                    console.log('🎯 product-comparison: Handling main form in compare mode');
                    e.preventDefault();
                    e.stopPropagation();
                    const input = document.getElementById('dealshubInput');
                    if (input && input.value.trim()) {
                        this.handleCompareSearch(input.value.trim());
                    }
                }
            });
        }

        if (conversationForm) {
            conversationForm.addEventListener('submit', (e) => {
                if (window.chatModeSelector && window.chatModeSelector.getCurrentMode() === 'compare') {
                    console.log('🎯 product-comparison: Handling conversation form in compare mode');
                    e.preventDefault();
                    e.stopPropagation();
                    const input = document.getElementById('conversationInput');
                    if (input && input.value.trim()) {
                        this.handleCompareSearch(input.value.trim());
                    }
                }
            });
        }
    }

    async handleCompareSearch(query) {
        console.log('🔍 Handling compare search:', query);

        // Check if it's a comparison query (contains "vs", "versus", etc.)
        const isComparison = /\b(vs\.?|versus|compared to|compare)\b/i.test(query);

        if (isComparison) {
            await this.compareProducts(query);
        } else {
            await this.searchProducts(query);
        }
    }

    async searchProducts(query) {
        try {
            console.log('🛍️ Searching products:', query);
            
            // Show loading state
            this.showLoading('Searching for products on Amazon and Flipkart...');

            const response = await fetch('/api/v2/compare/search', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    query: query,
                    session_id: this.sessionId
                })
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.detail || 'Search failed');
            }

            console.log('✅ Search results:', data);

            if (data.success && data.products && data.products.length > 0) {
                this.currentResults = data.products;
                this.displaySearchResults(data);
            } else {
                this.showError(data.message || 'No products found. Please try a different search term.');
            }

        } catch (error) {
            console.error('❌ Search error:', error);
            this.showError('Failed to search products: ' + error.message);
        }
    }

    async compareProducts(query) {
        try {
            console.log('⚖️ Comparing products:', query);
            
            // Show loading state
            this.showLoading('Comparing products from Flipkart...');

            const response = await fetch('/api/v2/compare/compare', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    query: query,
                    session_id: this.sessionId
                })
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.detail || 'Comparison failed');
            }

            console.log('✅ Comparison results:', data);

            if (data.success && data.data) {
                this.displayComparisonResults(data.data);
            } else {
                this.showError(data.message || 'Comparison failed. Please try again.');
            }

        } catch (error) {
            console.error('❌ Comparison error:', error);
            this.showError('Failed to compare products: ' + error.message);
        }
    }

    showLoading(message = 'Loading...') {
        // Hide welcome state
        const welcomeState = document.getElementById('welcomeState');
        if (welcomeState) {
            welcomeState.style.display = 'none';
        }

        // Create or update loading container
        let loadingContainer = document.getElementById('compareLoadingContainer');
        
        if (!loadingContainer) {
            loadingContainer = document.createElement('div');
            loadingContainer.id = 'compareLoadingContainer';
            loadingContainer.className = 'compare-loading-container';
            
            const chatContainer = document.querySelector('.chat-container');
            if (chatContainer) {
                chatContainer.appendChild(loadingContainer);
            }
        }

        loadingContainer.innerHTML = `
            <div class="compare-loading-content">
                <div class="loading-spinner"></div>
                <p class="loading-message">${message}</p>
            </div>
        `;
        loadingContainer.style.display = 'flex';
    }

    hideLoading() {
        const loadingContainer = document.getElementById('compareLoadingContainer');
        if (loadingContainer) {
            loadingContainer.style.display = 'none';
        }
    }

    showError(message) {
        this.hideLoading();
        
        let errorContainer = document.getElementById('compareErrorContainer');
        
        if (!errorContainer) {
            errorContainer = document.createElement('div');
            errorContainer.id = 'compareErrorContainer';
            errorContainer.className = 'compare-error-container';
            
            const chatContainer = document.querySelector('.chat-container');
            if (chatContainer) {
                chatContainer.appendChild(errorContainer);
            }
        }

        errorContainer.innerHTML = `
            <div class="compare-error-content">
                <div class="error-icon">
                    <i class="fas fa-exclamation-circle"></i>
                </div>
                <h3>Oops! Something went wrong</h3>
                <p>${message}</p>
                <button class="retry-button" onclick="window.location.reload()">
                    <i class="fas fa-redo"></i> Try Again
                </button>
            </div>
        `;
        errorContainer.style.display = 'flex';
    }

    displaySearchResults(data) {
        this.hideLoading();
        
        // Hide welcome state
        const welcomeState = document.getElementById('welcomeState');
        if (welcomeState) {
            welcomeState.style.display = 'none';
        }

        // Create or update results container
        let resultsContainer = document.getElementById('compareResultsContainer');
        
        if (!resultsContainer) {
            resultsContainer = document.createElement('div');
            resultsContainer.id = 'compareResultsContainer';
            resultsContainer.className = 'compare-results-container';
            
            const chatContainer = document.querySelector('.chat-container');
            if (chatContainer) {
                chatContainer.appendChild(resultsContainer);
            }
        }

        // Build products HTML
        const productsHTML = data.products.map((product, index) => {
            const features = product.features || [];
            const featuresHTML = features.slice(0, 6).map(feature => 
                `<li><i class="fas fa-check"></i> ${feature}</li>`
            ).join('');

            const scraperBadge = product.scraper_method === 'Playwright' 
                ? '<span class="scraper-badge playwright">🎭 Playwright</span>'
                : '<span class="scraper-badge selenium">🌐 Selenium</span>';

            return `
                <div class="product-card" style="animation-delay: ${index * 0.1}s">
                    <div class="product-header">
                        <span class="product-source-badge ${product.source.toLowerCase()}">${product.source}</span>
                        ${scraperBadge}
                    </div>
                    <div class="product-image-container">
                        <img src="${product.image_url || '/images/placeholder.jpg'}" 
                             alt="${product.title}" 
                             class="product-image"
                             onerror="this.src='/images/placeholder.jpg'">
                    </div>
                    <div class="product-details">
                        <h3 class="product-title">${product.title}</h3>
                        <div class="product-price-container">
                            <span class="product-price">₹${product.price ? product.price.toLocaleString() : 'N/A'}</span>
                            ${product.original_price ? `<span class="product-original-price">₹${product.original_price.toLocaleString()}</span>` : ''}
                        </div>
                        ${product.rating ? `
                        <div class="product-rating">
                            <span class="rating-stars">${this.renderStars(product.rating)}</span>
                            <span class="rating-value">${product.rating}</span>
                            ${product.reviews_count ? `<span class="reviews-count">(${product.reviews_count.toLocaleString()} reviews)</span>` : ''}
                        </div>
                        ` : ''}
                        ${features.length > 0 ? `
                        <div class="product-features">
                            <ul>${featuresHTML}</ul>
                        </div>
                        ` : ''}
                    </div>
                    <div class="product-actions">
                        <a href="${product.product_url || '#'}" 
                           target="_blank" 
                           rel="noopener noreferrer" 
                           class="buy-now-button">
                            <i class="fas fa-shopping-cart"></i> Buy Now
                        </a>
                    </div>
                </div>
            `;
        }).join('');

        resultsContainer.innerHTML = `
            <div class="results-header">
                <h2>
                    <i class="fas fa-search"></i> 
                    Search Results for "${data.query}"
                </h2>
                <p class="results-meta">
                    Found ${data.total_results} products from ${data.sources.join(', ')}
                </p>
                <button class="new-search-button" onclick="window.location.reload()">
                    <i class="fas fa-plus"></i> New Search
                </button>
            </div>
            <div class="products-grid">
                ${productsHTML}
            </div>
        `;

        resultsContainer.style.display = 'block';
    }

    displayComparisonResults(data) {
        this.hideLoading();
        
        // Hide welcome state
        const welcomeState = document.getElementById('welcomeState');
        if (welcomeState) {
            welcomeState.style.display = 'none';
        }

        // Create or update results container
        let resultsContainer = document.getElementById('compareResultsContainer');
        
        if (!resultsContainer) {
            resultsContainer = document.createElement('div');
            resultsContainer.id = 'compareResultsContainer';
            resultsContainer.className = 'compare-results-container';
            
            const chatContainer = document.querySelector('.chat-container');
            if (chatContainer) {
                chatContainer.appendChild(resultsContainer);
            }
        }

        const product1 = data.product1;
        const product2 = data.product2;
        const comparison = data.comparison || {};

        const renderProductCard = (product, productNum) => {
            const features = product.features || [];
            const featuresHTML = features.slice(0, 6).map(feature => 
                `<li><i class="fas fa-check"></i> ${feature}</li>`
            ).join('');

            const isWinner = comparison.overall_winner === `product${productNum}`;
            const scraperBadge = product.scraper_method === 'Playwright' 
                ? '<span class="scraper-badge playwright">🎭 Playwright</span>'
                : '<span class="scraper-badge selenium">🌐 Selenium</span>';

            return `
                <div class="comparison-product-card ${isWinner ? 'winner' : ''}">
                    ${isWinner ? '<div class="winner-badge"><i class="fas fa-crown"></i> Recommended</div>' : ''}
                    <div class="product-header">
                        <span class="product-source-badge ${product.source.toLowerCase()}">${product.source}</span>
                        ${scraperBadge}
                    </div>
                    <div class="product-image-container">
                        <img src="${product.image_url || '/images/placeholder.jpg'}" 
                             alt="${product.title}" 
                             class="product-image"
                             onerror="this.src='/images/placeholder.jpg'">
                    </div>
                    <div class="product-details">
                        <h3 class="product-title">${product.title}</h3>
                        <div class="product-price-container">
                            <span class="product-price">₹${product.price ? product.price.toLocaleString() : 'N/A'}</span>
                        </div>
                        ${product.rating ? `
                        <div class="product-rating">
                            <span class="rating-stars">${this.renderStars(product.rating)}</span>
                            <span class="rating-value">${product.rating}</span>
                        </div>
                        ` : ''}
                        ${features.length > 0 ? `
                        <div class="product-features">
                            <h4>Features:</h4>
                            <ul>${featuresHTML}</ul>
                        </div>
                        ` : ''}
                        ${comparison[`product${productNum}_pros`] && comparison[`product${productNum}_pros`].length > 0 ? `
                        <div class="product-pros">
                            <h4>Pros:</h4>
                            <ul>
                                ${comparison[`product${productNum}_pros`].map(pro => `<li><i class="fas fa-plus-circle"></i> ${pro}</li>`).join('')}
                            </ul>
                        </div>
                        ` : ''}
                        ${comparison[`product${productNum}_cons`] && comparison[`product${productNum}_cons`].length > 0 ? `
                        <div class="product-cons">
                            <h4>Cons:</h4>
                            <ul>
                                ${comparison[`product${productNum}_cons`].map(con => `<li><i class="fas fa-minus-circle"></i> ${con}</li>`).join('')}
                            </ul>
                        </div>
                        ` : ''}
                    </div>
                    <div class="product-actions">
                        <a href="${product.product_url || '#'}" 
                           target="_blank" 
                           rel="noopener noreferrer" 
                           class="buy-now-button ${isWinner ? 'winner' : ''}">
                            <i class="fas fa-shopping-cart"></i> Buy Now
                        </a>
                    </div>
                </div>
            `;
        };

        resultsContainer.innerHTML = `
            <div class="results-header">
                <h2>
                    <i class="fas fa-balance-scale"></i> 
                    Product Comparison
                </h2>
                <p class="results-meta">${data.query}</p>
                <button class="new-search-button" onclick="window.location.reload()">
                    <i class="fas fa-plus"></i> New Comparison
                </button>
            </div>
            
            ${comparison.recommendation ? `
            <div class="comparison-recommendation">
                <div class="recommendation-icon">
                    <i class="fas fa-lightbulb"></i>
                </div>
                <div class="recommendation-content">
                    <h3>Our Recommendation</h3>
                    <p>${comparison.recommendation}</p>
                </div>
            </div>
            ` : ''}
            
            <div class="comparison-grid">
                ${renderProductCard(product1, 1)}
                <div class="comparison-divider">
                    <div class="vs-badge">VS</div>
                </div>
                ${renderProductCard(product2, 2)}
            </div>
        `;

        resultsContainer.style.display = 'block';
    }

    renderStars(rating) {
        const fullStars = Math.floor(rating);
        const hasHalfStar = rating % 1 >= 0.5;
        const emptyStars = 5 - fullStars - (hasHalfStar ? 1 : 0);

        let stars = '';
        for (let i = 0; i < fullStars; i++) {
            stars += '<i class="fas fa-star"></i>';
        }
        if (hasHalfStar) {
            stars += '<i class="fas fa-star-half-alt"></i>';
        }
        for (let i = 0; i < emptyStars; i++) {
            stars += '<i class="far fa-star"></i>';
        }
        return stars;
    }
}

// Initialize when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    window.productComparisonHandler = new ProductComparisonHandler();
});
