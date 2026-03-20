// Home page specific JavaScript functionality

document.addEventListener('DOMContentLoaded', function() {
    initializeHeroSlider();
    initializeSmartSearch();
    initializeFeaturedProducts();
    initializeOfferCountdown();
    initializePlantCareReminders();
    initializeNewsletterForm();
    initializeReviewSlider();
    console.log('Home page functionality initialized');
});

// Hero slider functionality
function initializeHeroSlider() {
    const slides = document.querySelectorAll('.hero-slide');
    const dots = document.querySelectorAll('.hero-dot');
    const prevBtn = document.querySelector('.hero-prev');
    const nextBtn = document.querySelector('.hero-next');
    
    if (slides.length === 0) return;
    
    let currentSlide = 0;
    const slideCount = slides.length;
    
    // Auto slide interval
    let slideInterval = setInterval(nextSlide, 5000);
    
    // Navigation event listeners
    if (prevBtn) prevBtn.addEventListener('click', prevSlide);
    if (nextBtn) nextBtn.addEventListener('click', nextSlide);
    
    // Dot navigation
    dots.forEach((dot, index) => {
        dot.addEventListener('click', () => goToSlide(index));
    });
    
    // Pause on hover
    const heroSection = document.querySelector('.hero');
    if (heroSection) {
        heroSection.addEventListener('mouseenter', pauseSlider);
        heroSection.addEventListener('mouseleave', resumeSlider);
    }
    
    function nextSlide() {
        currentSlide = (currentSlide + 1) % slideCount;
        updateSlider();
    }
    
    function prevSlide() {
        currentSlide = (currentSlide - 1 + slideCount) % slideCount;
        updateSlider();
    }
    
    function goToSlide(index) {
        currentSlide = index;
        updateSlider();
        resetInterval();
    }
    
    function updateSlider() {
        // Update slides
        slides.forEach((slide, index) => {
            slide.classList.toggle('active', index === currentSlide);
        });
        
        // Update dots
        dots.forEach((dot, index) => {
            dot.classList.toggle('active', index === currentSlide);
        });
    }
    
    function pauseSlider() {
        clearInterval(slideInterval);
    }
    
    function resumeSlider() {
        resetInterval();
    }
    
    function resetInterval() {
        clearInterval(slideInterval);
        slideInterval = setInterval(nextSlide, 5000);
    }
    
    // Touch/swipe support for mobile
    let touchStartX = 0;
    let touchEndX = 0;
    
    if (heroSection) {
        heroSection.addEventListener('touchstart', function(e) {
            touchStartX = e.changedTouches[0].screenX;
        });
        
        heroSection.addEventListener('touchend', function(e) {
            touchEndX = e.changedTouches[0].screenX;
            handleSwipe();
        });
    }
    
    function handleSwipe() {
        const swipeThreshold = 50;
        const diff = touchStartX - touchEndX;
        
        if (Math.abs(diff) > swipeThreshold) {
            if (diff > 0) {
                nextSlide();
            } else {
                prevSlide();
            }
            resetInterval();
        }
    }
}

// Smart plant search functionality
function initializeSmartSearch() {
    const smartSearchInput = document.getElementById('smartSearchInput');
    const smartSearchBtn = document.getElementById('smartSearchBtn');
    const lightRequirement = document.getElementById('lightRequirement');
    const plantType = document.getElementById('plantType');
    const careLevel = document.getElementById('careLevel');
    const petFriendly = document.getElementById('petFriendly');
    
    if (!smartSearchInput || !smartSearchBtn) return;
    
    smartSearchBtn.addEventListener('click', performSmartSearch);
    smartSearchInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            performSmartSearch();
        }
    });
    
    // Filter change handlers
    [lightRequirement, plantType, careLevel, petFriendly].forEach(filter => {
        if (filter) {
            filter.addEventListener('change', performSmartSearch);
        }
    });
    
    async function performSmartSearch() {
        const query = smartSearchInput.value.trim();
        const filters = {
            light: lightRequirement?.value || '',
            type: plantType?.value || '',
            care: careLevel?.value || '',
            petSafe: petFriendly?.value || ''
        };
        
        if (!query && !Object.values(filters).some(v => v)) {
            showNotification('Please enter search terms or select filters', 'warning');
            return;
        }
        
        showLoading();
        
        try {
            const searchParams = new URLSearchParams({
                q: query,
                ...filters
            });
            
            const response = await fetch(`/api/plants/smart-search?${searchParams}`);
            const data = await response.json();
            
            if (data.success) {
                displaySmartSearchResults(data.plants, query);
            } else {
                throw new Error(data.message || 'Search failed');
            }
        } catch (error) {
            console.error('Smart search error:', error);
            showNotification('Search failed. Please try again.', 'error');
        } finally {
            hideLoading();
        }
    }
    
    function displaySmartSearchResults(plants, query) {
        // Create results modal or redirect to results page
        const resultsContainer = document.getElementById('smartSearchResults');
        
        if (resultsContainer) {
            // Display results in modal
            const html = plants.map(plant => `
                <div class="search-result-item">
                    <img src="${plant.image}" alt="${plant.name}">
                    <div class="result-info">
                        <h4>${plant.name}</h4>
                        <p>${plant.description}</p>
                        <div class="result-features">
                            <span class="light-req">${plant.light_requirement}</span>
                            <span class="care-level">${plant.care_level}</span>
                            ${plant.pet_friendly ? '<span class="pet-safe">Pet Safe</span>' : ''}
                        </div>
                        <div class="result-price">₹${plant.price}</div>
                    </div>
                    <div class="result-actions">
                        <button onclick="quickViewPlant('${plant.id}')" class="btn btn-secondary">
                            Quick View
                        </button>
                        <button onclick="addToCart('${plant.id}')" class="btn btn-primary">
                            Add to Cart
                        </button>
                    </div>
                </div>
            `).join('');
            
            resultsContainer.innerHTML = html;
            showSearchModal();
        } else {
            // Redirect to search results page
            window.location.href = `/search-results?q=${encodeURIComponent(query)}&smart=true`;
        }
    }
}

// Featured products loading and display
function initializeFeaturedProducts() {
    loadFeaturedProducts();
    
    async function loadFeaturedProducts() {
        try {
            const response = await fetch('/api/products/featured');
            const data = await response.json();
            
            if (data.success) {
                displayFeaturedProducts(data.products);
            }
        } catch (error) {
            console.error('Featured products loading error:', error);
        }
    }
    
    function displayFeaturedProducts(products) {
        const container = document.getElementById('featuredProducts');
        if (!container) return;
        
        const html = products.map(product => `
            <div class="product-card" data-product-id="${product.id}">
                <div class="product-image">
                    <img src="${product.image}" alt="${product.name}" loading="lazy">
                    ${product.discount > 0 ? `<div class="product-badge">${product.discount}% OFF</div>` : ''}
                    <div class="product-actions">
                        <button class="product-action-btn btn-wishlist" data-product-id="${product.id}" title="Add to Wishlist">
                            <i class="far fa-heart"></i>
                        </button>
                        <button class="product-action-btn" onclick="quickViewProduct('${product.id}')" title="Quick View">
                            <i class="fas fa-eye"></i>
                        </button>
                    </div>
                </div>
                <div class="product-info">
                    <h3 class="product-title">${product.name}</h3>
                    <p class="product-description">${product.description}</p>
                    
                    ${product.features ? `
                    <div class="product-features">
                        ${product.features.map(feature => `
                            <span class="product-feature">
                                <i class="fas fa-leaf"></i> ${feature}
                            </span>
                        `).join('')}
                    </div>
                    ` : ''}
                    
                    <div class="product-rating">
                        <div class="rating-stars">
                            ${generateStars(product.rating)}
                        </div>
                        <span class="rating-count">(${product.review_count} reviews)</span>
                    </div>
                    
                    <div class="product-price">
                        <span class="price-current">₹${product.price}</span>
                        ${product.original_price > product.price ? 
                            `<span class="price-original">₹${product.original_price}</span>` : ''
                        }
                        ${product.discount > 0 ? 
                            `<span class="price-discount">${product.discount}% OFF</span>` : ''
                        }
                    </div>
                    
                    <div class="product-buttons">
                        <button class="btn-add-cart" data-product-id="${product.id}">
                            <i class="fas fa-shopping-cart"></i> Add to Cart
                        </button>
                        <button class="btn-quick-view" onclick="quickViewProduct('${product.id}')">
                            <i class="fas fa-eye"></i>
                        </button>
                    </div>
                </div>
            </div>
        `).join('');
        
        container.innerHTML = html;
        
        // Add stagger animation
        const cards = container.querySelectorAll('.product-card');
        cards.forEach((card, index) => {
            card.style.animationDelay = `${index * 0.1}s`;
            card.classList.add('fade-in');
        });
    }
    
    function generateStars(rating) {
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

// Offer countdown timer
function initializeOfferCountdown() {
    const countdownElements = document.querySelectorAll('.offer-countdown');
    
    countdownElements.forEach(countdown => {
        const endDate = new Date(countdown.getAttribute('data-end')).getTime();
        updateCountdown(countdown, endDate);
        
        const interval = setInterval(() => {
            updateCountdown(countdown, endDate);
        }, 1000);
        
        // Store interval for cleanup
        countdown.setAttribute('data-interval', interval);
    });
    
    function updateCountdown(element, endTime) {
        const now = new Date().getTime();
        const timeLeft = endTime - now;
        
        if (timeLeft > 0) {
            const days = Math.floor(timeLeft / (1000 * 60 * 60 * 24));
            const hours = Math.floor((timeLeft % (1000 * 60 * 60 * 24)) / (1000 * 60 * 60));
            const minutes = Math.floor((timeLeft % (1000 * 60 * 60)) / (1000 * 60));
            const seconds = Math.floor((timeLeft % (1000 * 60)) / 1000);
            
            const daysEl = element.querySelector('#days');
            const hoursEl = element.querySelector('#hours');
            const minutesEl = element.querySelector('#minutes');
            const secondsEl = element.querySelector('#seconds');
            
            if (daysEl) daysEl.textContent = days.toString().padStart(2, '0');
            if (hoursEl) hoursEl.textContent = hours.toString().padStart(2, '0');
            if (minutesEl) minutesEl.textContent = minutes.toString().padStart(2, '0');
            if (secondsEl) secondsEl.textContent = seconds.toString().padStart(2, '0');
        } else {
            // Countdown finished
            element.innerHTML = '<div class="countdown-finished">Offer Expired!</div>';
            clearInterval(element.getAttribute('data-interval'));
        }
    }
}

// Plant care reminder form
function initializePlantCareReminders() {
    const reminderForm = document.querySelector('.reminder-form');
    
    if (!reminderForm) return;
    
    reminderForm.addEventListener('submit', async function(e) {
        e.preventDefault();
        
        const formData = new FormData(this);
        const data = {
            name: formData.get('name') || this.querySelector('input[placeholder*="Name"]').value,
            phone: formData.get('phone') || this.querySelector('input[placeholder*="WhatsApp"]').value,
            plant_type: formData.get('plant_type') || this.querySelector('select').value
        };
        
        if (!data.name || !data.phone || !data.plant_type) {
            showNotification('Please fill all fields', 'warning');
            return;
        }
        
        try {
            showLoading();
            
            const response = await fetch('/api/plant-care/reminders', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(data)
            });
            
            const result = await response.json();
            
            if (result.success) {
                showNotification('Plant care reminders set up successfully! 🌱', 'success');
                this.reset();
            } else {
                throw new Error(result.message || 'Failed to set up reminders');
            }
        } catch (error) {
            console.error('Reminder setup error:', error);
            showNotification('Failed to set up reminders. Please try again.', 'error');
        } finally {
            hideLoading();
        }
    });
}

// Newsletter subscription
function initializeNewsletterForm() {
    const newsletterForms = document.querySelectorAll('.newsletter-form, .newsletter-form-large');
    
    newsletterForms.forEach(form => {
        form.addEventListener('submit', async function(e) {
            e.preventDefault();
            
            const emailInput = this.querySelector('input[type="email"]');
            const email = emailInput.value.trim();
            
            if (!email || !isValidEmail(email)) {
                showNotification('Please enter a valid email address', 'warning');
                return;
            }
            
            const submitBtn = this.querySelector('button[type="submit"]');
            const originalText = submitBtn.innerHTML;
            
            try {
                submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i>';
                submitBtn.disabled = true;
                
                const response = await fetch('/api/newsletter/subscribe', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({ email })
                });
                
                const result = await response.json();
                
                if (result.success) {
                    showNotification('Successfully subscribed to newsletter! 📧', 'success');
                    this.reset();
                } else {
                    throw new Error(result.message || 'Subscription failed');
                }
            } catch (error) {
                console.error('Newsletter subscription error:', error);
                showNotification('Subscription failed. Please try again.', 'error');
            } finally {
                submitBtn.innerHTML = originalText;
                submitBtn.disabled = false;
            }
        });
    });
    
    function isValidEmail(email) {
        const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        return emailRegex.test(email);
    }
}

// Review slider (if multiple reviews)
function initializeReviewSlider() {
    const reviewsContainer = document.querySelector('.reviews-grid');
    
    if (!reviewsContainer) return;
    
    // Add touch/swipe support for review cards on mobile
    if (window.innerWidth <= 768) {
        let isDown = false;
        let startX;
        let scrollLeft;
        
        reviewsContainer.addEventListener('mousedown', (e) => {
            isDown = true;
            startX = e.pageX - reviewsContainer.offsetLeft;
            scrollLeft = reviewsContainer.scrollLeft;
        });
        
        reviewsContainer.addEventListener('mouseleave', () => {
            isDown = false;
        });
        
        reviewsContainer.addEventListener('mouseup', () => {
            isDown = false;
        });
        
        reviewsContainer.addEventListener('mousemove', (e) => {
            if (!isDown) return;
            e.preventDefault();
            const x = e.pageX - reviewsContainer.offsetLeft;
            const walk = (x - startX) * 2;
            reviewsContainer.scrollLeft = scrollLeft - walk;
        });
    }
}

// Quick view functionality
window.quickViewProduct = async function(productId) {
    try {
        showLoading();
        
        const response = await fetch(`/api/products/${productId}`);
        const data = await response.json();
        
        if (data.success) {
            showProductQuickView(data.product);
        } else {
            throw new Error(data.message || 'Failed to load product');
        }
    } catch (error) {
        console.error('Quick view error:', error);
        showNotification('Failed to load product details', 'error');
    } finally {
        hideLoading();
    }
};

function showProductQuickView(product) {
    const modal = document.createElement('div');
    modal.className = 'quick-view-modal';
    modal.innerHTML = `
        <div class="quick-view-content">
            <button class="quick-view-close">&times;</button>
            <div class="quick-view-body">
                <div class="quick-view-image">
                    <img src="${product.image}" alt="${product.name}">
                </div>
                <div class="quick-view-info">
                    <h2>${product.name}</h2>
                    <div class="quick-view-rating">
                        ${generateStars(product.rating)}
                        <span>(${product.review_count} reviews)</span>
                    </div>
                    <p class="quick-view-description">${product.description}</p>
                    <div class="quick-view-features">
                        <h4>Plant Features:</h4>
                        <ul>
                            <li><strong>Light:</strong> ${product.light_requirement}</li>
                            <li><strong>Water:</strong> ${product.water_requirement}</li>
                            <li><strong>Care Level:</strong> ${product.care_level}</li>
                            <li><strong>Pet Safe:</strong> ${product.pet_friendly ? 'Yes' : 'No'}</li>
                        </ul>
                    </div>
                    <div class="quick-view-price">
                        <span class="price">₹${product.price}</span>
                        ${product.original_price > product.price ? 
                            `<span class="original-price">₹${product.original_price}</span>` : ''
                        }
                    </div>
                    <div class="quick-view-actions">
                        <button class="btn btn-primary btn-add-cart" data-product-id="${product.id}">
                            Add to Cart
                        </button>
                        <button class="btn btn-secondary" onclick="window.location.href='/product/${product.id}'">
                            View Details
                        </button>
                    </div>
                </div>
            </div>
        </div>
    `;
    
    document.body.appendChild(modal);
    
    // Close modal functionality
    const closeBtn = modal.querySelector('.quick-view-close');
    closeBtn.addEventListener('click', () => {
        document.body.removeChild(modal);
    });
    
    modal.addEventListener('click', (e) => {
        if (e.target === modal) {
            document.body.removeChild(modal);
        }
    });
    
    // Animate in
    setTimeout(() => {
        modal.classList.add('show');
    }, 10);
}

// Initialize intersection observer for animations
function initializeScrollAnimations() {
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    };
    
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('animate');
            }
        });
    }, observerOptions);
    
    // Observe home page sections
    const animateElements = document.querySelectorAll(
        '.category-card, .product-card, .tip-card, .service-card, .review-card'
    );
    
    animateElements.forEach(el => {
        observer.observe(el);
    });
}

// Initialize scroll animations when page loads
document.addEventListener('DOMContentLoaded', initializeScrollAnimations);