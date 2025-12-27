// Chat Mode Selector - Handles switching between Coupons and Compare modes
class ChatModeSelector {
    constructor() {
        this.currentMode = 'coupons';
        this.init();
    }

    init() {
        this.setupEventListeners();
    }

    setupEventListeners() {
        const modeRadios = document.querySelectorAll('input[name="chatMode"]');
        
        modeRadios.forEach(radio => {
            radio.addEventListener('change', (e) => {
                this.handleModeChange(e.target.value);
            });
        });
    }

    handleModeChange(mode) {
        this.currentMode = mode;

        if (mode === 'coupons') {
            this.enableCouponsMode();
        } else if (mode === 'compare') {
            this.enableCompareMode();
        }
    }

    enableCouponsMode() {
        // Re-enable search functionality
        const searchInput = document.getElementById('dealshubInput');
        const conversationInput = document.getElementById('conversationInput');
        const form = document.getElementById('dealshubForm');
        const conversationForm = document.getElementById('conversationForm');

        if (searchInput) {
            searchInput.disabled = false;
            searchInput.placeholder = 'Ask about deals, products, brands, or categories...';
            searchInput.style.opacity = '1';
        }

        if (conversationInput) {
            conversationInput.disabled = false;
            conversationInput.placeholder = 'Ask me anything...';
            conversationInput.style.opacity = '1';
        }

        if (form) {
            form.style.opacity = '1';
            form.style.pointerEvents = 'auto';
        }

        if (conversationForm) {
            conversationForm.style.opacity = '1';
            conversationForm.style.pointerEvents = 'auto';
        }

        // Hide compare message if it exists
        const compareMsg = document.getElementById('compareMessage');
        if (compareMsg) {
            compareMsg.style.display = 'none';
        }

        // Show welcome section
        const welcomeState = document.getElementById('welcomeState');
        if (welcomeState) {
            welcomeState.style.display = 'flex';
        }
    }

    enableCompareMode() {
        console.log('🔄 Switching to Compare Mode');
        
        // Enable search functionality for compare mode
        const searchInput = document.getElementById('dealshubInput');
        const conversationInput = document.getElementById('conversationInput');
        const form = document.getElementById('dealshubForm');
        const conversationForm = document.getElementById('conversationForm');

        if (searchInput) {
            searchInput.disabled = false;
            searchInput.placeholder = 'Search products (e.g., "iPhone 17" or "iPhone 17 vs iPhone 16")...';
            searchInput.style.opacity = '1';
        }

        if (conversationInput) {
            conversationInput.disabled = false;
            conversationInput.placeholder = 'Search or compare products...';
            conversationInput.style.opacity = '1';
        }

        if (form) {
            form.style.opacity = '1';
            form.style.pointerEvents = 'auto';
        }

        if (conversationForm) {
            conversationForm.style.opacity = '1';
            conversationForm.style.pointerEvents = 'auto';
        }

        // Show welcome section
        const welcomeState = document.getElementById('welcomeState');
        if (welcomeState) {
            welcomeState.style.display = 'flex';
        }
    }

    getCurrentMode() {
        return this.currentMode;
    }
}

// Initialize Chat Mode Selector when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    window.chatModeSelector = new ChatModeSelector();
});
