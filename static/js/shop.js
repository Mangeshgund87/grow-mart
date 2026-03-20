// Shop Page JavaScript

// Initialize shop functionality
document.addEventListener('DOMContentLoaded', function() {
    initializeFilters();
    initializeSorting();
    initializeViewMode();
    initializePriceRange();
});

// Filter functionality
function initializeFilters() {
    const filterCheckboxes = document.querySelectorAll('.filter-checkbox input');
    filterCheckboxes.forEach(checkbox => {
        checkbox.addEventListener('change', applyFilters);
    });
}

// Apply filters
function applyFilters() {
    const filters = {};
    
    // Collect all active filters
    const lightFilters = document.querySelectorAll('input[value="low"], input[value="medium"], input[value="bright"]');
    const careFilters = document.querySelectorAll('input[value="easy"], input[value="medium"], input[value="advanced"]');
    const petSafeFilter = document.querySelector('input[value="yes"]');
    
    lightFilters.forEach(filter => {
        if (filter.checked && ['low', 'medium', 'bright'].includes(filter.value)) {
            filters.light = filter.value;
        }
    });
    
    careFilters.forEach(filter => {
        if (filter.checked && ['easy', 'medium', 'advanced'].includes(filter.value)) {
            filters.care = filter.value;
        }
    });
    
    if (petSafeFilter && petSafeFilter.checked) {
        filters.pet_safe = 'yes';
    }
    
    // Get price range
    const priceMin = document.getElementById('priceMin');
    const priceMax = document.getElementById('priceMax');
    if (priceMin) filters.price_min = priceMin.value;
    if (priceMax) filters.price_max = priceMax.value;
    
    // Update URL and reload
    updateURL(filters);
}

// Price range functionality
function initializePriceRange() {
    const priceMin = document.getElementById('priceMin');
    const priceMax = document.getElementById('priceMax');
    const priceMinValue = document.getElementById('priceMinValue');
    const priceMaxValue = document.getElementById('priceMaxValue');
    
    if (priceMin && priceMax && priceMinValue && priceMaxValue) {
        priceMin.addEventListener('input', function() {
            priceMinValue.textContent = this.value;
        });
        
        priceMax.addEventListener('input', function() {
            priceMaxValue.textContent = this.value;
        });
        
        priceMin.addEventListener('change', applyFilters);
        priceMax.addEventListener('change', applyFilters);
    }
}

// Sorting functionality
function initializeSorting() {
    const sortSelect = document.getElementById('sortSelect');
    if (sortSelect) {
        const urlParams = new URLSearchParams(window.location.search);
        const currentSort = urlParams.get('sort');
        if (currentSort) {
            sortSelect.value = currentSort;
        }
    }
}

function applySorting() {
    const sortSelect = document.getElementById('sortSelect');
    if (sortSelect) {
        const sortValue = sortSelect.value;
        const urlParams = new URLSearchParams(window.location.search);
        urlParams.set('sort', sortValue);
        window.location.search = urlParams.toString();
    }
}

// Add to cart functionality
function addToCart(productId) {
    fetch('/api/cart/add', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            product_id: productId,
            quantity: 1
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showNotification('Product added to cart!', 'success');
            updateCartCount();
        } else {
            showNotification(data.message || 'Failed to add to cart', 'error');
        }
    })
    .catch(error => {
        console.error('Error:', error);
        showNotification('Please log in to add items to cart', 'error');
    });
}

// Show notification
function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.innerHTML = `
        <i class="fas fa-${type === 'success' ? 'check-circle' : type === 'error' ? 'exclamation-triangle' : 'info-circle'}"></i>
        <span>${message}</span>
        <button class="notification-close" onclick="this.parentElement.remove()">
            <i class="fas fa-times"></i>
        </button>
    `;
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        if (notification.parentElement) {
            notification.remove();
        }
    }, 5000);
}