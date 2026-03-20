// About Page JavaScript

document.addEventListener("DOMContentLoaded", function () {
  // Counter Animation for Stats
  function animateCounter(element) {
    const target = parseInt(
      element.getAttribute("data-target") ||
        element.textContent.replace(/[^0-9]/g, "")
    );
    const duration = 2000;
    const increment = target / (duration / 16);
    let current = 0;

    const updateCounter = () => {
      current += increment;
      if (current < target) {
        element.textContent = Math.floor(current).toLocaleString();
        requestAnimationFrame(updateCounter);
      } else {
        element.textContent = target.toLocaleString();
        // Add back any suffix (like +)
        const originalText = element.getAttribute("data-original");
        if (originalText && originalText.includes("+")) {
          element.textContent += "+";
        }
        if (originalText && originalText.includes("%")) {
          element.textContent += "%";
        }
      }
    };

    updateCounter();
  }

  // Intersection Observer for animations
  const observerOptions = {
    threshold: 0.3,
    rootMargin: "0px 0px -50px 0px",
  };

  const observer = new IntersectionObserver(function (entries) {
    entries.forEach((entry) => {
      if (
        entry.isIntersecting &&
        !entry.target.classList.contains("animated")
      ) {
        entry.target.classList.add("animated");

        // Animate stat numbers
        if (
          entry.target.classList.contains("stat-number") ||
          entry.target.classList.contains("impact-number")
        ) {
          const originalText = entry.target.textContent;
          entry.target.setAttribute("data-original", originalText);
          animateCounter(entry.target);
        }

        // Fade in elements
        entry.target.style.opacity = "1";
        entry.target.style.transform = "translateY(0)";
      }
    });
  }, observerOptions);

  // Observe stats
  const stats = document.querySelectorAll(".stat-number, .impact-number");
  stats.forEach((stat) => {
    observer.observe(stat);
  });

  // Observe cards for fade-in animation
  const cards = document.querySelectorAll(
    ".value-item, .team-member, .cert-item, .mv-card"
  );
  cards.forEach((card, index) => {
    card.style.opacity = "0";
    card.style.transform = "translateY(30px)";
    card.style.transition = `opacity 0.6s ease ${
      index * 0.1
    }s, transform 0.6s ease ${index * 0.1}s`;
    observer.observe(card);
  });

  // Timeline items animation
  const timelineItems = document.querySelectorAll(".highlight-item");
  timelineItems.forEach((item, index) => {
    item.style.opacity = "0";
    item.style.transform = "translateX(-30px)";
    item.style.transition = `opacity 0.6s ease ${
      index * 0.2
    }s, transform 0.6s ease ${index * 0.2}s`;
    observer.observe(item);
  });

  // Feature items animation
  const featureItems = document.querySelectorAll(".feature-item");
  featureItems.forEach((item, index) => {
    item.style.opacity = "0";
    item.style.transform = "translateX(-30px)";
    item.style.transition = `opacity 0.6s ease ${
      index * 0.15
    }s, transform 0.6s ease ${index * 0.15}s`;
    observer.observe(item);
  });

  // Parallax effect for hero
  let ticking = false;
  window.addEventListener("scroll", function () {
    if (!ticking) {
      window.requestAnimationFrame(function () {
        const scrolled = window.pageYOffset;
        const heroImage = document.querySelector(".hero-bg img");
        if (heroImage) {
          heroImage.style.transform = `translateY(${scrolled * 0.5}px)`;
        }
        ticking = false;
      });
      ticking = true;
    }
  });

  // Add hover sound effect (optional)
  const interactiveElements = document.querySelectorAll(
    ".btn-primary, .btn-secondary, .team-member, .cert-item"
  );
  interactiveElements.forEach((element) => {
    element.addEventListener("mouseenter", function () {
      // Add subtle scale effect
      this.style.transition = "transform 0.3s ease";
    });
  });

  // Smooth scroll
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

  // Image overlay play button
  const imageOverlays = document.querySelectorAll(".image-overlay");
  imageOverlays.forEach((overlay) => {
    overlay.addEventListener("click", function () {
      // In a real implementation, this would open a video modal
      alert("Video feature coming soon!");
    });
  });
});

// Progress bar for page scroll
window.addEventListener("scroll", function () {
  const winScroll =
    document.body.scrollTop || document.documentElement.scrollTop;
  const height =
    document.documentElement.scrollHeight -
    document.documentElement.clientHeight;
  const scrolled = (winScroll / height) * 100;

  // You can create a progress bar element and update it here
  // For now, this is a placeholder for future enhancement
});
