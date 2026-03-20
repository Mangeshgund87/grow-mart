// Contact Page JavaScript

// FAQ Toggle Functionality
function toggleFAQ(element) {
  const faqItem = element.closest(".faq-item");
  const allFaqItems = document.querySelectorAll(".faq-item");

  // Close all other FAQ items
  allFaqItems.forEach((item) => {
    if (item !== faqItem && item.classList.contains("active")) {
      item.classList.remove("active");
    }
  });

  // Toggle current FAQ item
  faqItem.classList.toggle("active");
}

// Get Directions Function
function getDirections(location) {
  const locations = {
    mumbai:
      "https://maps.google.com/?q=123+Garden+Street+Green+Valley+Mumbai+400001",
    pune: "https://maps.google.com/?q=456+Plant+Avenue+Koregaon+Park+Pune+411001",
    bangalore:
      "https://maps.google.com/?q=789+Green+Gardens+Whitefield+Bangalore+560066",
  };

  if (locations[location]) {
    window.open(locations[location], "_blank");
  }
}

// Live Chat Function
function openChat() {
  // In a real implementation, this would open a chat widget
  alert(
    "Live chat feature coming soon! For immediate assistance, please call us at +91 98765 43210 or email info@growmart.com"
  );
}

// Form Validation and Enhancement
document.addEventListener("DOMContentLoaded", function () {
  const contactForm = document.getElementById("contactForm");

  if (contactForm) {
    // Add floating label effect
    const formInputs = contactForm.querySelectorAll("input, textarea, select");

    formInputs.forEach((input) => {
      // Add focus/blur animations
      input.addEventListener("focus", function () {
        this.parentElement.classList.add("focused");
      });

      input.addEventListener("blur", function () {
        if (!this.value) {
          this.parentElement.classList.remove("focused");
        }
      });

      // Check if already has value
      if (input.value) {
        input.parentElement.classList.add("focused");
      }
    });

    // Form submission
    contactForm.addEventListener("submit", function (e) {
      const submitBtn = this.querySelector(".submit-btn");
      const originalText = submitBtn.innerHTML;

      // Disable button and show loading state
      submitBtn.disabled = true;
      submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Sending...';

      // Re-enable after submission (handled by server response)
      setTimeout(() => {
        submitBtn.disabled = false;
        submitBtn.innerHTML = originalText;
      }, 3000);
    });
  }

  // Add scroll animations
  const observerOptions = {
    threshold: 0.1,
    rootMargin: "0px 0px -100px 0px",
  };

  const observer = new IntersectionObserver(function (entries) {
    entries.forEach((entry) => {
      if (entry.isIntersecting) {
        entry.target.style.opacity = "1";
        entry.target.style.transform = "translateY(0)";
      }
    });
  }, observerOptions);

  // Observe elements for animation
  const animatedElements = document.querySelectorAll(
    ".method-card, .info-card, .faq-item"
  );
  animatedElements.forEach((el) => {
    el.style.opacity = "0";
    el.style.transform = "translateY(30px)";
    el.style.transition = "opacity 0.6s ease, transform 0.6s ease";
    observer.observe(el);
  });
});

// Smooth scroll for anchor links
document.querySelectorAll('a[href^="#"]').forEach((anchor) => {
  anchor.addEventListener("click", function (e) {
    const href = this.getAttribute("href");
    if (href !== "#") {
      e.preventDefault();
      const target = document.querySelector(href);
      if (target) {
        target.scrollIntoView({
          behavior: "smooth",
          block: "start",
        });
      }
    }
  });
});
