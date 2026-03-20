// Main JavaScript functionality for Grow Mart

document.addEventListener("DOMContentLoaded", function () {
  // Initialize all components
  initializeNavigation();
  initializeSearch();
  initializeCartWishlist();
  initializeMobileMenu();
  initializeScrollEffects();
  initializeLoadingState();
  initializeFormValidation();
  initializeNotifications();
  initializeModernHeader();

  console.log("Grow Mart website initialized");
});

// Modern Header functionality
function initializeModernHeader() {
  const header = document.querySelector(".modern-header");
  const mobileToggle = document.querySelector(".mobile-toggle");
  const mobileMenu = document.querySelector(".mobile-menu");
  const mobileOverlay = document.querySelector(".mobile-menu-overlay");
  const mobileClose = document.querySelector(".mobile-close");
  const menuLinks = document.querySelectorAll(".menu-link");
  const searchClear = document.querySelector(".search-clear");
  const searchField = document.querySelector(".search-field");

  // Scroll effect
  if (header) {
    window.addEventListener("scroll", () => {
      if (window.scrollY > 50) {
        header.classList.add("scrolled");
      } else {
        header.classList.remove("scrolled");
      }
    });
  }

  // Mobile menu toggle
  if (mobileToggle && mobileMenu && mobileOverlay) {
    mobileToggle.addEventListener("click", () => {
      mobileToggle.classList.toggle("active");
      mobileMenu.classList.toggle("active");
      mobileOverlay.classList.toggle("active");
      document.body.style.overflow = mobileMenu.classList.contains("active")
        ? "hidden"
        : "";
    });

    mobileClose?.addEventListener("click", closeMobileMenu);
    mobileOverlay.addEventListener("click", closeMobileMenu);

    // Close menu when clicking on links
    document.querySelectorAll(".mobile-nav a").forEach((link) => {
      link.addEventListener("click", closeMobileMenu);
    });
  }

  function closeMobileMenu() {
    mobileToggle?.classList.remove("active");
    mobileMenu?.classList.remove("active");
    mobileOverlay?.classList.remove("active");
    document.body.style.overflow = "";
  }

  // Active menu item
  const currentPath = window.location.pathname;
  menuLinks.forEach((link) => {
    if (link.getAttribute("href") === currentPath) {
      link.closest(".menu-item")?.classList.add("active");
    }
  });

  // Search clear button
  if (searchField && searchClear) {
    searchField.addEventListener("input", () => {
      searchClear.style.display = searchField.value ? "block" : "none";
    });

    searchClear.addEventListener("click", () => {
      searchField.value = "";
      searchClear.style.display = "none";
      searchField.focus();
    });
  }

  // Close mobile menu on resize
  window.addEventListener("resize", () => {
    if (window.innerWidth > 991) {
      closeMobileMenu();
    }
  });
}

// Navigation functionality
function initializeNavigation() {
  const navbar = document.querySelector(".navbar, .header-navbar");
  const navLinks = document.querySelectorAll(".nav-link, .menu-link");

  // Add scroll effect to navbar
  window.addEventListener("scroll", () => {
    if (window.scrollY > 100) {
      navbar.classList.add("scrolled");
    } else {
      navbar.classList.remove("scrolled");
    }
  });

  // Active link highlighting
  navLinks.forEach((link) => {
    if (link.getAttribute("href") === window.location.pathname) {
      link.classList.add("active");
    }
  });

  // Smooth scrolling for anchor links
  document.querySelectorAll('a[href^="#"]').forEach((anchor) => {
    anchor.addEventListener("click", function (e) {
      e.preventDefault();
      const targetId = this.getAttribute("href").substring(1);
      const targetElement = document.getElementById(targetId);

      if (targetElement) {
        targetElement.scrollIntoView({
          behavior: "smooth",
          block: "start",
        });
      }
    });
  });
}

// Search functionality
function initializeSearch() {
  const searchInput = document.querySelector(".search-input, .search-field");
  const searchSuggestions = document.querySelector(
    ".search-suggestions, .search-dropdown",
  );
  const searchForm = document.querySelector(".search-form, .search-wrapper");

  if (!searchInput) return;

  let searchTimeout;

  // Search suggestions
  searchInput.addEventListener("input", function () {
    const query = this.value.trim();

    clearTimeout(searchTimeout);

    if (query.length < 2) {
      hideSuggestions();
      return;
    }

    searchTimeout = setTimeout(() => {
      fetchSearchSuggestions(query);
    }, 300);
  });

  // Hide suggestions when clicking outside
  document.addEventListener("click", function (e) {
    if (
      !e.target.closest(".search-container") &&
      !e.target.closest(".navbar-search")
    ) {
      hideSuggestions();
    }
  });

  // Search form submission
  if (searchForm) {
    searchForm.addEventListener("submit", function (e) {
      e.preventDefault();
      const query = searchInput.value.trim();
      if (query) {
        performSearch(query);
      }
    });
  }

  async function fetchSearchSuggestions(query) {
    try {
      showLoading();
      const response = await fetch(
        `/api/search/suggestions?q=${encodeURIComponent(query)}`,
      );
      const data = await response.json();

      if (data.success) {
        displaySuggestions(data.suggestions);
      }
    } catch (error) {
      console.error("Search suggestions error:", error);
    } finally {
      hideLoading();
    }
  }

  function displaySuggestions(suggestions) {
    if (!suggestions || suggestions.length === 0) {
      hideSuggestions();
      return;
    }

    const html = suggestions
      .map(
        (suggestion) => `
            <div class="suggestion-item" data-value="${suggestion.value}">
                <i class="${suggestion.icon}"></i>
                <span>${suggestion.label}</span>
                <small>${suggestion.category}</small>
            </div>
        `,
      )
      .join("");

    searchSuggestions.innerHTML = html;
    searchSuggestions.classList.add("show");

    // Add click handlers
    searchSuggestions.querySelectorAll(".suggestion-item").forEach((item) => {
      item.addEventListener("click", function () {
        searchInput.value = this.getAttribute("data-value");
        hideSuggestions();
        performSearch(this.getAttribute("data-value"));
      });
    });
  }

  function hideSuggestions() {
    searchSuggestions.classList.remove("show");
  }

  function performSearch(query) {
    showLoading();
    window.location.href = `/search?q=${encodeURIComponent(query)}`;
  }
}

// Cart and Wishlist functionality
function initializeCartWishlist() {
  updateCartCount();
  updateWishlistCount();

  // Add to cart buttons
  document.addEventListener("click", function (e) {
    // Handle both btn-add-cart and add-to-cart-btn classes
    if (
      e.target.classList.contains("btn-add-cart") ||
      e.target.closest(".btn-add-cart") ||
      e.target.classList.contains("add-to-cart-btn") ||
      e.target.closest(".add-to-cart-btn")
    ) {
      e.preventDefault();
      const button = e.target.classList.contains("btn-add-cart")
        ? e.target
        : e.target.classList.contains("add-to-cart-btn")
          ? e.target
          : e.target.closest(".btn-add-cart") ||
            e.target.closest(".add-to-cart-btn");
      const productId = button.getAttribute("data-product-id");
      if (productId) {
        addToCart(productId, button);
      }
    }

    // Wishlist buttons
    if (
      e.target.classList.contains("btn-wishlist") ||
      e.target.closest(".btn-wishlist")
    ) {
      e.preventDefault();
      const button = e.target.classList.contains("btn-wishlist")
        ? e.target
        : e.target.closest(".btn-wishlist");
      const productId = button.getAttribute("data-product-id");
      toggleWishlist(productId, button);
    }
  });

  async function addToCart(productId, button) {
    if (!productId) return;

    const originalText = button.innerHTML;
    button.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Adding...';
    button.disabled = true;

    try {
      const response = await fetch("/api/cart/add", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ product_id: productId, quantity: 1 }),
      });

      const data = await response.json();

      if (response.status === 401) {
        // User not logged in
        showNotification("Please login to add items to cart", "warning");
        setTimeout(() => {
          window.location.href = "/create-test-user"; // Auto-login test user
        }, 1000);
      } else if (data.success) {
        button.innerHTML = '<i class="fas fa-check"></i> Added!';
        updateCartCount();
        showNotification("Product added to cart!", "success");

        setTimeout(() => {
          button.innerHTML = originalText;
          button.disabled = false;
        }, 2000);
      } else {
        throw new Error(data.message || "Failed to add to cart");
      }
    } catch (error) {
      console.error("Add to cart error:", error);
      showNotification(error.message || "Failed to add to cart", "error");
      button.innerHTML = originalText;
      button.disabled = false;
    }
  }

  async function toggleWishlist(productId, button) {
    if (!productId) return;

    const isInWishlist = button.classList.contains("in-wishlist");
    const icon = button.querySelector("i");

    try {
      const response = await fetch("/api/wishlist/toggle", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ product_id: productId }),
      });

      const data = await response.json();

      if (data.success) {
        if (data.in_wishlist) {
          button.classList.add("in-wishlist");
          icon.classList.remove("far");
          icon.classList.add("fas");
          showNotification("Added to wishlist!", "success");
        } else {
          button.classList.remove("in-wishlist");
          icon.classList.remove("fas");
          icon.classList.add("far");
          showNotification("Removed from wishlist", "info");
        }
        updateWishlistCount();
      }
    } catch (error) {
      console.error("Wishlist toggle error:", error);
      showNotification("Failed to update wishlist", "error");
    }
  }

  async function updateCartCount() {
    try {
      const response = await fetch("/api/cart/count");
      const data = await response.json();

      if (data.success) {
        const cartBadge = document.getElementById("cartCount");
        if (cartBadge) {
          cartBadge.textContent = data.count;
          cartBadge.style.display = data.count > 0 ? "flex" : "none";
        }
      }
    } catch (error) {
      console.error("Cart count update error:", error);
    }
  }

  async function updateWishlistCount() {
    try {
      const response = await fetch("/api/wishlist/count");
      const data = await response.json();

      if (data.success) {
        const wishlistBadge = document.getElementById("wishlistCount");
        if (wishlistBadge) {
          wishlistBadge.textContent = data.count;
          wishlistBadge.style.display = data.count > 0 ? "flex" : "none";
        }
      }
    } catch (error) {
      console.error("Wishlist count update error:", error);
    }
  }
}

// Mobile menu functionality
function initializeMobileMenu() {
  const mobileToggle = document.querySelector(".mobile-menu-toggle");
  const navMenu = document.querySelector(".nav-menu");
  const body = document.body;

  if (!mobileToggle || !navMenu) return;

  // Mobile menu toggle
  mobileToggle.addEventListener("click", function (e) {
    e.stopPropagation();
    this.classList.toggle("active");
    navMenu.classList.toggle("active");
    body.classList.toggle("menu-open");

    // Animate hamburger
    const spans = this.querySelectorAll("span");
    if (this.classList.contains("active")) {
      spans[0].style.transform = "rotate(45deg) translate(6px, 6px)";
      spans[1].style.opacity = "0";
      spans[2].style.transform = "rotate(-45deg) translate(6px, -6px)";
    } else {
      spans[0].style.transform = "none";
      spans[1].style.opacity = "1";
      spans[2].style.transform = "none";
    }
  });

  // Close menu when clicking outside
  document.addEventListener("click", function (e) {
    if (
      !e.target.closest(".mobile-menu-toggle") &&
      !e.target.closest(".nav-menu") &&
      navMenu.classList.contains("active")
    ) {
      closeMobileMenu();
    }
  });

  // Close menu when clicking on nav links
  navMenu.querySelectorAll(".nav-link").forEach((link) => {
    link.addEventListener("click", function () {
      closeMobileMenu();
    });
  });

  // Close menu on window resize to desktop
  let resizeTimer;
  window.addEventListener("resize", function () {
    clearTimeout(resizeTimer);
    resizeTimer = setTimeout(function () {
      if (window.innerWidth > 768) {
        closeMobileMenu();
      }
    }, 250);
  });

  // Helper function to close mobile menu
  function closeMobileMenu() {
    mobileToggle.classList.remove("active");
    navMenu.classList.remove("active");
    body.classList.remove("menu-open");

    const spans = mobileToggle.querySelectorAll("span");
    spans[0].style.transform = "none";
    spans[1].style.opacity = "1";
    spans[2].style.transform = "none";
  }

  // Prevent body scroll when menu is open
  const style = document.createElement("style");
  style.innerHTML = `
        body.menu-open {
            overflow: hidden;
        }
        
        @media (max-width: 768px) {
            body.menu-open .nav-menu {
                display: flex !important;
            }
        }
    `;
  document.head.appendChild(style);
}

// Scroll effects and animations
function initializeScrollEffects() {
  // Intersection Observer for animations
  const observerOptions = {
    threshold: 0.1,
    rootMargin: "0px 0px -50px 0px",
  };

  const observer = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) {
        entry.target.classList.add("animate");
      }
    });
  }, observerOptions);

  // Observe elements for animation
  const animateElements = document.querySelectorAll(
    ".fade-in, .slide-in-left, .slide-in-right",
  );
  animateElements.forEach((el) => observer.observe(el));

  // Parallax effect for hero images
  window.addEventListener("scroll", () => {
    const scrolled = window.pageYOffset;
    const parallaxElements = document.querySelectorAll(".parallax");

    parallaxElements.forEach((element) => {
      const speed = element.getAttribute("data-speed") || 0.5;
      const yPos = -(scrolled * speed);
      element.style.transform = `translateY(${yPos}px)`;
    });
  });

  // Back to top button
  const backToTopBtn = createBackToTopButton();

  window.addEventListener("scroll", () => {
    if (window.scrollY > 300) {
      backToTopBtn.classList.add("show");
    } else {
      backToTopBtn.classList.remove("show");
    }
  });
}

// Loading state management
function initializeLoadingState() {
  window.showLoading = function () {
    const overlay = document.getElementById("loadingOverlay");
    if (overlay) {
      overlay.classList.add("show");
    }
  };

  window.hideLoading = function () {
    const overlay = document.getElementById("loadingOverlay");
    if (overlay) {
      overlay.classList.remove("show");
    }
  };

  // Hide loading on page load
  window.addEventListener("load", hideLoading);
}

// Form validation
function initializeFormValidation() {
  const forms = document.querySelectorAll("form[data-validate]");

  forms.forEach((form) => {
    form.addEventListener("submit", function (e) {
      if (!validateForm(this)) {
        e.preventDefault();
      }
    });

    // Real-time validation
    const inputs = form.querySelectorAll("input, textarea, select");
    inputs.forEach((input) => {
      input.addEventListener("blur", function () {
        validateField(this);
      });

      input.addEventListener("input", function () {
        if (this.classList.contains("error")) {
          validateField(this);
        }
      });
    });
  });

  function validateForm(form) {
    const inputs = form.querySelectorAll("input, textarea, select");
    let isValid = true;

    inputs.forEach((input) => {
      if (!validateField(input)) {
        isValid = false;
      }
    });

    return isValid;
  }

  function validateField(field) {
    const value = field.value.trim();
    const type = field.type;
    const required = field.required;
    let isValid = true;

    // Clear previous errors
    clearFieldError(field);

    // Required validation
    if (required && !value) {
      showFieldError(field, "This field is required");
      return false;
    }

    // Type-specific validation
    if (value) {
      switch (type) {
        case "email":
          if (!isValidEmail(value)) {
            showFieldError(field, "Please enter a valid email address");
            isValid = false;
          }
          break;
        case "tel":
          if (!isValidPhone(value)) {
            showFieldError(field, "Please enter a valid phone number");
            isValid = false;
          }
          break;
        case "password":
          if (value.length < 6) {
            showFieldError(field, "Password must be at least 6 characters");
            isValid = false;
          }
          break;
      }
    }

    return isValid;
  }

  function showFieldError(field, message) {
    field.classList.add("error");

    let errorElement = field.parentNode.querySelector(".error-message");
    if (!errorElement) {
      errorElement = document.createElement("div");
      errorElement.className = "error-message";
      field.parentNode.appendChild(errorElement);
    }
    errorElement.textContent = message;
  }

  function clearFieldError(field) {
    field.classList.remove("error");
    const errorElement = field.parentNode.querySelector(".error-message");
    if (errorElement) {
      errorElement.remove();
    }
  }

  function isValidEmail(email) {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return emailRegex.test(email);
  }

  function isValidPhone(phone) {
    const phoneRegex = /^[\+]?[1-9][\d]{0,15}$/;
    return phoneRegex.test(phone.replace(/\s/g, ""));
  }
}

// Notification system
function initializeNotifications() {
  // Create notification container
  const container = document.createElement("div");
  container.id = "notificationContainer";
  container.className = "notification-container";
  document.body.appendChild(container);

  window.showNotification = function (message, type = "info", duration = 5000) {
    const notification = document.createElement("div");
    notification.className = `notification notification-${type}`;

    const iconMap = {
      success: "fas fa-check-circle",
      error: "fas fa-exclamation-circle",
      warning: "fas fa-exclamation-triangle",
      info: "fas fa-info-circle",
    };

    notification.innerHTML = `
            <i class="${iconMap[type]}"></i>
            <span>${message}</span>
            <button class="notification-close"><i class="fas fa-times"></i></button>
        `;

    container.appendChild(notification);

    // Show notification
    setTimeout(() => {
      notification.classList.add("show");
    }, 100);

    // Auto hide
    const hideTimeout = setTimeout(() => {
      hideNotification(notification);
    }, duration);

    // Close button
    notification
      .querySelector(".notification-close")
      .addEventListener("click", () => {
        clearTimeout(hideTimeout);
        hideNotification(notification);
      });

    return notification;
  };

  function hideNotification(notification) {
    notification.classList.add("hide");
    setTimeout(() => {
      if (notification.parentNode) {
        notification.parentNode.removeChild(notification);
      }
    }, 300);
  }
}

// Utility functions
function createBackToTopButton() {
  const button = document.createElement("button");
  button.className = "back-to-top";
  button.innerHTML = '<i class="fas fa-chevron-up"></i>';
  button.setAttribute("aria-label", "Back to top");

  button.addEventListener("click", () => {
    window.scrollTo({
      top: 0,
      behavior: "smooth",
    });
  });

  document.body.appendChild(button);
  return button;
}

// Lazy loading for images
function initializeLazyLoading() {
  const imageObserver = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) {
        const img = entry.target;
        img.src = img.getAttribute("data-src");
        img.classList.remove("lazy");
        imageObserver.unobserve(img);
      }
    });
  });

  const lazyImages = document.querySelectorAll("img[data-src]");
  lazyImages.forEach((img) => imageObserver.observe(img));
}

// Initialize lazy loading
document.addEventListener("DOMContentLoaded", initializeLazyLoading);

// Global error handler
window.addEventListener("error", function (e) {
  console.error("Global error:", e.error);
  // You can send error reports to your server here
});

// Handle fetch errors globally
window.addEventListener("unhandledrejection", function (e) {
  console.error("Unhandled promise rejection:", e.reason);
  // You can send error reports to your server here
});

// Export functions for use in other modules
window.GrowMart = {
  showLoading,
  hideLoading,
  showNotification,
};
