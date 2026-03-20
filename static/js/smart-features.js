// Smart Features JavaScript - AI Plant Diagnosis, Recommendations, and Chatbot

class SmartFeatures {
  constructor() {
    this.apiBase = "/api/smart";
    this.chatbot = null;
    this.plantFinder = null;
    this.weatherService = null;
    this.init();
  }

  init() {
    this.initializeChatbot();
    this.initializePlantFinder();
    this.initializeDiagnosis();
    this.initializeWeatherService();
    this.initializeIrrigationDashboard();
    this.setupEventListeners();
  }

  // Plant Diagnosis Features
  initializeDiagnosis() {
    const diagnosisSection = document.querySelector(".plant-diagnosis");
    if (!diagnosisSection) return;

    this.setupImageUpload();
    this.setupDiagnosisForm();
  }

  setupImageUpload() {
    const uploadArea = document.querySelector(".upload-area");
    const fileInput = document.querySelector("#plant-image");
    const previewContainer = document.querySelector(".image-preview");

    if (!uploadArea || !fileInput) return;

    // Click to upload
    uploadArea.addEventListener("click", () => {
      fileInput.click();
    });

    // Drag and drop
    uploadArea.addEventListener("dragover", (e) => {
      e.preventDefault();
      uploadArea.classList.add("dragover");
    });

    uploadArea.addEventListener("dragleave", () => {
      uploadArea.classList.remove("dragover");
    });

    uploadArea.addEventListener("drop", (e) => {
      e.preventDefault();
      uploadArea.classList.remove("dragover");

      const files = e.dataTransfer.files;
      if (files.length > 0) {
        this.handleImageUpload(files[0]);
      }
    });

    // File input change
    fileInput.addEventListener("change", (e) => {
      if (e.target.files.length > 0) {
        this.handleImageUpload(e.target.files[0]);
      }
    });
  }

  handleImageUpload(file) {
    // Validate file type
    if (!file.type.startsWith("image/")) {
      this.showNotification("Please select a valid image file", "error");
      return;
    }

    // Validate file size (5MB limit)
    if (file.size > 5 * 1024 * 1024) {
      this.showNotification("Image size should be less than 5MB", "error");
      return;
    }

    // Show preview
    this.showImagePreview(file);

    // Enable diagnosis form
    const diagnosisForm = document.querySelector(".diagnosis-form");
    if (diagnosisForm) {
      diagnosisForm.style.display = "grid";
    }
  }

  showImagePreview(file) {
    const previewContainer =
      document.querySelector(".image-preview") || document.createElement("div");
    previewContainer.className = "image-preview";

    const reader = new FileReader();
    reader.onload = (e) => {
      previewContainer.innerHTML = `
                <img src="${e.target.result}" alt="Plant image preview" 
                     style="max-width: 200px; max-height: 200px; border-radius: 10px;">
                <button type="button" class="remove-image" onclick="this.parentElement.remove()">
                    <i class="fas fa-times"></i> Remove
                </button>
            `;
    };
    reader.readAsDataURL(file);

    const uploadArea = document.querySelector(".upload-area");
    uploadArea.appendChild(previewContainer);
  }

  setupDiagnosisForm() {
    const diagnoseBtn = document.querySelector(".diagnose-btn");
    if (!diagnoseBtn) return;

    diagnoseBtn.addEventListener("click", async () => {
      await this.performDiagnosis();
    });
  }

  async performDiagnosis() {
    const fileInput = document.querySelector("#plant-image");
    const plantNameInput = document.querySelector("#plant-name");
    const descriptionInput = document.querySelector("#plant-description");
    const diagnoseBtn = document.querySelector(".diagnose-btn");

    if (!fileInput.files[0]) {
      this.showNotification("Please select an image first", "error");
      return;
    }

    // Show loading
    const originalText = diagnoseBtn.innerHTML;
    diagnoseBtn.innerHTML =
      '<span class="loading-spinner"></span> Analyzing...';
    diagnoseBtn.disabled = true;

    try {
      const formData = new FormData();
      formData.append("image", fileInput.files[0]);
      formData.append("plant_name", plantNameInput?.value || "");
      formData.append("description", descriptionInput?.value || "");

      const response = await fetch(`${this.apiBase}/diagnose`, {
        method: "POST",
        body: formData,
      });

      const result = await response.json();

      if (result.success) {
        this.displayDiagnosisResults(result.diagnosis);
        this.showNotification("Diagnosis completed successfully!", "success");
      } else {
        throw new Error(result.message || "Diagnosis failed");
      }
    } catch (error) {
      console.error("Diagnosis error:", error);
      this.showNotification(
        "Failed to analyze plant. Please try again.",
        "error"
      );
    } finally {
      diagnoseBtn.innerHTML = originalText;
      diagnoseBtn.disabled = false;
    }
  }

  displayDiagnosisResults(diagnosis) {
    const resultsContainer =
      document.querySelector(".diagnosis-results") ||
      this.createDiagnosisResultsContainer();

    const confidenceColor = this.getConfidenceColor(diagnosis.confidence);
    const healthStatusClass =
      diagnosis.health_status?.toLowerCase() || "unknown";

    resultsContainer.innerHTML = `
            <div class="diagnosis-header-result">
                <h3><i class="fas fa-microscope"></i> Diagnosis Results</h3>
                <div class="health-status ${healthStatusClass}">
                    ${diagnosis.health_status || "Unknown"}
                </div>
                <div class="confidence-score" style="color: ${confidenceColor}">
                    <i class="fas fa-chart-line"></i>
                    ${Math.round(diagnosis.confidence * 100)}% Confidence
                </div>
            </div>
            
            <div class="diagnosis-content">
                ${
                  diagnosis.plant_identification &&
                  diagnosis.plant_identification !== "Unable to identify"
                    ? `<div class="diagnosis-section">
                        <h4><i class="fas fa-leaf"></i> Plant Identification</h4>
                        <p><strong>${diagnosis.plant_identification}</strong></p>
                    </div>`
                    : ""
                }
                
                ${
                  diagnosis.problems_detected?.length > 0
                    ? `<div class="diagnosis-section">
                        <h4><i class="fas fa-exclamation-triangle"></i> Problems Detected</h4>
                        <div class="problems-list">
                            ${diagnosis.problems_detected
                              .map(
                                (problem) =>
                                  `<span class="problem-tag">${problem}</span>`
                              )
                              .join("")}
                        </div>
                    </div>`
                    : ""
                }
                
                ${
                  diagnosis.symptoms?.length > 0
                    ? `<div class="diagnosis-section">
                        <h4><i class="fas fa-eye"></i> Visible Symptoms</h4>
                        <div class="symptoms-list">
                            ${diagnosis.symptoms
                              .map(
                                (symptom) =>
                                  `<span class="symptom-tag">${symptom}</span>`
                              )
                              .join("")}
                        </div>
                    </div>`
                    : ""
                }
                
                <div class="diagnosis-section">
                    <h4><i class="fas fa-stethoscope"></i> Detailed Diagnosis</h4>
                    <p>${diagnosis.diagnosis}</p>
                </div>
                
                <div class="diagnosis-section">
                    <h4><i class="fas fa-prescription-bottle-alt"></i> Treatment Recommendations</h4>
                    <p>${diagnosis.treatment}</p>
                </div>
                
                <div class="diagnosis-section">
                    <h4><i class="fas fa-shield-alt"></i> Prevention Tips</h4>
                    <p>${diagnosis.prevention}</p>
                </div>
            </div>
            
            <div class="diagnosis-actions">
                <button class="btn btn-primary" onclick="smartFeatures.bookConsultation()">
                    <i class="fas fa-calendar-plus"></i> Book Expert Consultation
                </button>
                <button class="btn btn-secondary" onclick="smartFeatures.searchRelatedProducts()">
                    <i class="fas fa-shopping-cart"></i> Find Treatment Products
                </button>
                <button class="btn btn-outline" onclick="smartFeatures.saveDiagnosis()">
                    <i class="fas fa-bookmark"></i> Save to My Garden
                </button>
            </div>
        `;

    resultsContainer.scrollIntoView({ behavior: "smooth" });
  }

  createDiagnosisResultsContainer() {
    const container = document.createElement("div");
    container.className = "diagnosis-results";

    const diagnosisSection = document.querySelector(
      ".plant-diagnosis .diagnosis-container"
    );
    diagnosisSection.appendChild(container);

    return container;
  }

  getConfidenceColor(confidence) {
    if (confidence >= 0.8) return "var(--success-color)";
    if (confidence >= 0.6) return "var(--warning-color)";
    return "var(--danger-color)";
  }

  // Plant Finder/Recommendations
  initializePlantFinder() {
    const finderSection = document.querySelector(".plant-finder");
    if (!finderSection) return;

    this.setupPlantFinderForm();
  }

  setupPlantFinderForm() {
    const findPlantsBtn = document.querySelector(".find-plants-btn");
    if (!findPlantsBtn) return;

    findPlantsBtn.addEventListener("click", async () => {
      await this.getPlantRecommendations();
    });

    // Auto-search on form changes
    const formInputs = document.querySelectorAll(
      ".requirements-form select, .requirements-form input"
    );
    formInputs.forEach((input) => {
      input.addEventListener(
        "change",
        this.debounce(() => {
          this.getPlantRecommendations();
        }, 1000)
      );
    });
  }

  async getPlantRecommendations() {
    const requirements = this.gatherFormRequirements();
    const findBtn = document.querySelector(".find-plants-btn");
    const resultsContainer = document.querySelector(".recommendations-grid");

    if (!resultsContainer) return;

    // Show loading
    const originalText = findBtn.innerHTML;
    findBtn.innerHTML =
      '<span class="loading-spinner"></span> Finding Perfect Plants...';
    findBtn.disabled = true;

    resultsContainer.innerHTML = this.createLoadingSkeletons(6);

    try {
      const response = await fetch(`${this.apiBase}/recommendations`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(requirements),
      });

      const result = await response.json();

      if (result.success) {
        this.displayRecommendations(result.recommendations);
      } else {
        throw new Error(result.message || "Failed to get recommendations");
      }
    } catch (error) {
      console.error("Recommendations error:", error);
      resultsContainer.innerHTML =
        '<p class="error-message">Failed to load recommendations. Please try again.</p>';
      this.showNotification("Failed to get plant recommendations", "error");
    } finally {
      findBtn.innerHTML = originalText;
      findBtn.disabled = false;
    }
  }

  gatherFormRequirements() {
    return {
      space: document.querySelector('[name="space"]')?.value || "indoor",
      light: document.querySelector('[name="light"]')?.value || "medium",
      care_level:
        document.querySelector('[name="care_level"]')?.value || "easy",
      pet_friendly:
        document.querySelector('[name="pet_friendly"]')?.checked || false,
      air_purifying:
        document.querySelector('[name="air_purifying"]')?.checked || false,
      special_needs:
        document.querySelector('[name="special_needs"]')?.value || "",
    };
  }

  displayRecommendations(recommendations) {
    const container = document.querySelector(".recommendations-grid");

    container.innerHTML = recommendations
      .map(
        (rec) => `
            <div class="recommendation-card" data-match="${rec.match_score}">
                <div class="rec-header">
                    <div class="plant-names">
                        <h4>${rec.plant_name}</h4>
                        <div class="botanical-name">${rec.botanical_name}</div>
                    </div>
                    <div class="match-score">
                        ${Math.round(rec.match_score * 100)}% Match
                    </div>
                </div>
                
                <div class="reasons-list">
                    <strong>Perfect for you because:</strong>
                    <ul>
                        ${rec.reasons
                          .map((reason) => `<li>${reason}</li>`)
                          .join("")}
                    </ul>
                </div>
                
                <div class="care-tips">
                    <i class="fas fa-info-circle"></i>
                    <strong>Quick Care Tip:</strong> ${rec.care_tips}
                </div>
                
                ${
                  rec.available_products?.length > 0
                    ? `
                    <div class="available-products">
                        <strong>Available in our store:</strong>
                        <div class="products-mini-grid">
                            ${rec.available_products
                              .map(
                                (product) => `
                                <div class="mini-product" onclick="window.location.href='/product/${
                                  product.id
                                }'">
                                    <img src="${
                                      product.image_url ||
                                      "/static/images/placeholder-plant.jpg"
                                    }" 
                                         alt="${product.name}">
                                    <div class="mini-product-name">${
                                      product.name
                                    }</div>
                                    <div class="mini-product-price">₹${
                                      product.price
                                    }</div>
                                    ${
                                      !product.in_stock
                                        ? '<div class="out-of-stock">Out of Stock</div>'
                                        : ""
                                    }
                                </div>
                            `
                              )
                              .join("")}
                        </div>
                    </div>
                `
                    : ""
                }
                
                <div class="rec-actions">
                    <button class="btn btn-primary btn-sm" onclick="smartFeatures.getCareSchedule('${
                      rec.plant_name
                    }')">
                        <i class="fas fa-calendar-alt"></i> Get Care Schedule
                    </button>
                    <button class="btn btn-outline btn-sm" onclick="smartFeatures.addToWishlist('${
                      rec.plant_name
                    }')">
                        <i class="fas fa-heart"></i> Add to Wishlist
                    </button>
                </div>
            </div>
        `
      )
      .join("");

    // Sort by match score
    this.sortRecommendationsByMatch();
  }

  sortRecommendationsByMatch() {
    const container = document.querySelector(".recommendations-grid");
    const cards = Array.from(
      container.querySelectorAll(".recommendation-card")
    );

    cards.sort((a, b) => {
      const scoreA = parseFloat(a.dataset.match);
      const scoreB = parseFloat(b.dataset.match);
      return scoreB - scoreA;
    });

    cards.forEach((card) => container.appendChild(card));
  }

  // Chatbot Integration
  initializeChatbot() {
    // Only initialize chatbot on pages where it's needed.
    // Skip on agricultural products page to avoid showing Plant Doctor.
    try {
      const path = window.location.pathname || "";
      const isAgriculturalPage =
        path.includes("agricultural") ||
        document.querySelector(".agricultural-products-page");
      if (isAgriculturalPage) return;
    } catch (e) {
      // If any error accessing DOM, default to not initializing to be safe
      return;
    }

    this.chatbot = new PlantChatbot();
  }

  // Weather Service
  initializeWeatherService() {
    if (navigator.geolocation) {
      this.loadWeatherRecommendations();
    }
  }

  async loadWeatherRecommendations() {
    try {
      // Get user location
      const location = await this.getUserLocation();

      const response = await fetch(`${this.apiBase}/weather-recommendations`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ location }),
      });

      const result = await response.json();

      if (result.success) {
        this.displayWeatherRecommendations(result);
      }
    } catch (error) {
      console.error("Weather service error:", error);
    }
  }

  getUserLocation() {
    return new Promise((resolve, reject) => {
      if ("geolocation" in navigator) {
        navigator.geolocation.getCurrentPosition(
          async (position) => {
            try {
              // Use reverse geocoding to get city name
              const response = await fetch(
                `https://api.openweathermap.org/geo/1.0/reverse?lat=${position.coords.latitude}&lon=${position.coords.longitude}&limit=1&appid=YOUR_API_KEY`
              );
              const data = await response.json();
              resolve(data[0]?.name || "Unknown Location");
            } catch {
              resolve("Unknown Location");
            }
          },
          () => resolve("Unknown Location")
        );
      } else {
        resolve("Unknown Location");
      }
    });
  }

  displayWeatherRecommendations(weatherData) {
    const container =
      document.querySelector(".weather-recommendations") ||
      this.createWeatherContainer();

    const weather = weatherData.weather;
    const recommendations = weatherData.recommendations;

    container.innerHTML = `
            <div class="weather-header">
                <div class="current-weather">
                    <div class="weather-icon">
                        <i class="fas ${this.getWeatherIcon(
                          weather.weather[0].main
                        )}"></i>
                    </div>
                    <div class="weather-info">
                        <h3>${Math.round(weather.main.temp)}°C</h3>
                        <div class="weather-desc">${
                          weather.weather[0].description
                        }</div>
                        <div class="humidity">Humidity: ${
                          weather.main.humidity
                        }%</div>
                    </div>
                </div>
                <div class="location-info">
                    <i class="fas fa-map-marker-alt"></i>
                    ${weather.name}
                </div>
            </div>
            
            <div class="recommendations-list">
                ${recommendations
                  .map(
                    (rec) => `
                    <div class="recommendation ${rec.type}">
                        <div class="rec-title">
                            <i class="fas ${this.getRecommendationIcon(
                              rec.type
                            )}"></i>
                            ${rec.title}
                        </div>
                        <div class="rec-message">${rec.message}</div>
                    </div>
                `
                  )
                  .join("")}
            </div>
        `;
  }

  getWeatherIcon(condition) {
    const icons = {
      Clear: "fa-sun",
      Clouds: "fa-cloud",
      Rain: "fa-cloud-rain",
      Snow: "fa-snowflake",
      Thunderstorm: "fa-bolt",
      Drizzle: "fa-cloud-drizzle",
      Mist: "fa-smog",
      Fog: "fa-smog",
    };
    return icons[condition] || "fa-cloud";
  }

  getRecommendationIcon(type) {
    const icons = {
      warning: "fa-exclamation-triangle",
      tip: "fa-lightbulb",
      info: "fa-info-circle",
    };
    return icons[type] || "fa-info-circle";
  }

  // Smart Irrigation Dashboard
  initializeIrrigationDashboard() {
    this.loadIrrigationSchedule();
    this.setupWateringActions();
  }

  async loadIrrigationSchedule() {
    try {
      const response = await fetch(`${this.apiBase}/irrigation-schedule`);
      const result = await response.json();

      if (result.success) {
        this.displayIrrigationSchedule(result.schedule);
      }
    } catch (error) {
      console.error("Irrigation schedule error:", error);
    }
  }

  displayIrrigationSchedule(schedule) {
    const container = document.querySelector(".schedule-grid");
    if (!container) return;

    container.innerHTML = schedule
      .map(
        (item) => `
            <div class="plant-schedule">
                <div class="plant-info">
                    <h4>${item.plant_name}</h4>
                    <div class="schedule-details">
                        <span><i class="fas fa-tint"></i> Every ${
                          item.frequency_days
                        } days</span>
                        <span><i class="fas fa-flask"></i> ${
                          item.amount_ml
                        }ml</span>
                        <span><i class="fas fa-clock"></i> Next: ${new Date(
                          item.next_watering
                        ).toLocaleDateString()}</span>
                    </div>
                </div>
                <div class="watering-actions">
                    <button class="water-btn" onclick="smartFeatures.markAsWatered(${
                      item.plant_id
                    })">
                        <i class="fas fa-tint"></i> Water Now
                    </button>
                    <div class="next-water">
                        ${this.getTimeUntilNextWatering(item.next_watering)}
                    </div>
                </div>
            </div>
        `
      )
      .join("");
  }

  getTimeUntilNextWatering(nextWatering) {
    const now = new Date();
    const next = new Date(nextWatering);
    const diffTime = next - now;
    const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));

    if (diffDays < 0) return "Overdue!";
    if (diffDays === 0) return "Due today";
    if (diffDays === 1) return "Due tomorrow";
    return `Due in ${diffDays} days`;
  }

  setupWateringActions() {
    // Event delegation for dynamically created buttons
    document.addEventListener("click", (e) => {
      if (e.target.matches(".water-btn") || e.target.closest(".water-btn")) {
        const btn = e.target.closest(".water-btn");
        const plantId = btn.getAttribute("onclick").match(/\d+/)[0];
        this.markAsWatered(parseInt(plantId));
      }
    });
  }

  async markAsWatered(plantId) {
    try {
      const response = await fetch(`${this.apiBase}/plant/${plantId}/water`, {
        method: "POST",
      });

      const result = await response.json();

      if (result.success) {
        this.showNotification("Plant watering recorded!", "success");
        this.loadIrrigationSchedule(); // Refresh the schedule
      } else {
        throw new Error(result.message);
      }
    } catch (error) {
      console.error("Watering error:", error);
      this.showNotification("Failed to record watering", "error");
    }
  }

  // Additional Features
  async getCareSchedule(plantName) {
    try {
      const response = await fetch(`${this.apiBase}/care-schedule`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          plant_name: plantName,
          plant_type: "houseplant",
          environment: "indoor",
        }),
      });

      const result = await response.json();

      if (result.success) {
        this.displayCareScheduleModal(result.schedule, plantName);
      } else {
        throw new Error(result.message);
      }
    } catch (error) {
      console.error("Care schedule error:", error);
      this.showNotification("Failed to get care schedule", "error");
    }
  }

  displayCareScheduleModal(schedule, plantName) {
    const modal = document.createElement("div");
    modal.className = "care-schedule-modal";
    modal.innerHTML = `
            <div class="modal-content">
                <div class="modal-header">
                    <h3><i class="fas fa-calendar-alt"></i> Care Schedule for ${plantName}</h3>
                    <button class="close-modal">&times;</button>
                </div>
                <div class="modal-body">
                    <div class="schedule-sections">
                        <div class="schedule-section">
                            <h4><i class="fas fa-tint"></i> Watering</h4>
                            <p><strong>Frequency:</strong> ${
                              schedule.watering.frequency
                            }</p>
                            <p><strong>Amount:</strong> ${
                              schedule.watering.amount
                            }</p>
                            <p><strong>Best Time:</strong> ${
                              schedule.watering.time
                            }</p>
                            <p><strong>Seasonal Notes:</strong> ${
                              schedule.watering.seasonal_variations
                            }</p>
                        </div>
                        
                        <div class="schedule-section">
                            <h4><i class="fas fa-sun"></i> Light</h4>
                            <p><strong>Requirement:</strong> ${
                              schedule.light.requirement
                            }</p>
                            <p><strong>Duration:</strong> ${
                              schedule.light.duration
                            }</p>
                            <p><strong>Positioning:</strong> ${
                              schedule.light.positioning
                            }</p>
                            <p><strong>Tips:</strong> ${
                              schedule.light.notes
                            }</p>
                        </div>
                        
                        <div class="schedule-section">
                            <h4><i class="fas fa-seedling"></i> Fertilizer</h4>
                            <p><strong>Frequency:</strong> ${
                              schedule.fertilizer.frequency
                            }</p>
                            <p><strong>Type:</strong> ${
                              schedule.fertilizer.type
                            }</p>
                            <p><strong>Season:</strong> ${
                              schedule.fertilizer.season
                            }</p>
                            <p><strong>Amount:</strong> ${
                              schedule.fertilizer.amount
                            }</p>
                        </div>
                        
                        <div class="schedule-section">
                            <h4><i class="fas fa-cut"></i> Pruning</h4>
                            <p><strong>Frequency:</strong> ${
                              schedule.pruning.frequency
                            }</p>
                            <p><strong>Timing:</strong> ${
                              schedule.pruning.timing
                            }</p>
                            <p><strong>Method:</strong> ${
                              schedule.pruning.method
                            }</p>
                        </div>
                        
                        <div class="schedule-section">
                            <h4><i class="fas fa-search"></i> Monitoring</h4>
                            <ul>
                                ${schedule.monitoring
                                  .map((item) => `<li>${item}</li>`)
                                  .join("")}
                            </ul>
                        </div>
                    </div>
                </div>
                <div class="modal-footer">
                    <button class="btn btn-primary" onclick="smartFeatures.saveToMyGarden('${plantName}')">
                        <i class="fas fa-bookmark"></i> Save to My Garden
                    </button>
                    <button class="btn btn-secondary" onclick="smartFeatures.closeModal()">
                        Close
                    </button>
                </div>
            </div>
        `;

    document.body.appendChild(modal);

    // Close modal events
    modal.querySelector(".close-modal").addEventListener("click", () => {
      this.closeModal();
    });

    modal.addEventListener("click", (e) => {
      if (e.target === modal) {
        this.closeModal();
      }
    });
  }

  closeModal() {
    const modal = document.querySelector(".care-schedule-modal");
    if (modal) {
      modal.remove();
    }
  }

  // Utility Functions
  createLoadingSkeletons(count) {
    return Array.from(
      { length: count },
      () => `
            <div class="recommendation-card skeleton-card">
                <div class="skeleton" style="height: 20px; margin-bottom: 10px;"></div>
                <div class="skeleton" style="height: 15px; margin-bottom: 10px; width: 60%;"></div>
                <div class="skeleton" style="height: 80px; margin-bottom: 10px;"></div>
                <div class="skeleton" style="height: 40px;"></div>
            </div>
        `
    ).join("");
  }

  createWeatherContainer() {
    const container = document.createElement("div");
    container.className = "weather-recommendations";

    const mainContent = document.querySelector("main") || document.body;
    mainContent.insertBefore(container, mainContent.firstChild);

    return container;
  }

  debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
      const later = () => {
        clearTimeout(timeout);
        func(...args);
      };
      clearTimeout(timeout);
      timeout = setTimeout(later, wait);
    };
  }

  showNotification(message, type = "info") {
    // Use the existing notification system
    if (window.showNotification) {
      window.showNotification(message, type);
    } else {
      alert(message); // Fallback
    }
  }

  setupEventListeners() {
    // Additional event listeners for smart features
    document.addEventListener("DOMContentLoaded", () => {
      // Auto-load features based on page
      const currentPage = window.location.pathname;

      if (
        currentPage.includes("smart-farming") ||
        currentPage.includes("plant-finder")
      ) {
        this.loadWeatherRecommendations();
      }

      if (
        currentPage.includes("dashboard") ||
        currentPage.includes("my-garden")
      ) {
        this.loadIrrigationSchedule();
      }
    });
  }
}

// Plant-specific Chatbot
class PlantChatbot {
  constructor() {
    this.isOpen = false;
    this.conversationHistory = [];
    this.init();
  }

  init() {
    this.createChatbotUI();
    this.setupEventListeners();
  }

  createChatbotUI() {
    const chatbotHTML = `
            <div class="plant-chatbot">
                <button class="chatbot-toggle" id="chatbotToggle">
                    <i class="fas fa-comments"></i>
                </button>
                
                <div class="chatbot-window" id="chatbotWindow">
                    <div class="chatbot-header">
                        <div class="bot-info">
                            <div class="bot-avatar">
                                <i class="fas fa-leaf"></i>
                            </div>
                            <div>
                                <div class="bot-name">Plant Doctor</div>
                                <div class="bot-status">Online • Ready to help</div>
                            </div>
                        </div>
                        <button class="close-chat" id="closeChat">
                            <i class="fas fa-times"></i>
                        </button>
                    </div>
                    
                    <div class="chat-messages" id="chatMessages">
                        <div class="message bot">
                            <div class="message-content">
                                <p>Hi! I'm your Plant Doctor 🌱</p>
                                <p>I can help you with:</p>
                                <ul>
                                    <li>Plant identification & diagnosis</li>
                                    <li>Care instructions & schedules</li>
                                    <li>Problem solving & treatment</li>
                                    <li>Product recommendations</li>
                                </ul>
                                <p>What can I help you with today?</p>
                                <div class="quick-suggestions">
                                    <button class="suggestion-btn" data-message="My plant has yellow leaves">Yellow Leaves</button>
                                    <button class="suggestion-btn" data-message="How often should I water my plants?">Watering Schedule</button>
                                    <button class="suggestion-btn" data-message="I want to buy a low-maintenance plant">Easy Care Plants</button>
                                    <button class="suggestion-btn" data-message="My plant has bugs">Pest Problems</button>
                                </div>
                            </div>
                        </div>
                    </div>
                    
                    <div class="chat-input">
                        <div class="input-container">
                            <input type="text" id="chatInput" placeholder="Ask me anything about plants...">
                            <button class="send-btn" id="sendMessage">
                                <i class="fas fa-paper-plane"></i>
                            </button>
                        </div>
                    </div>
                </div>
            </div>
        `;

    document.body.insertAdjacentHTML("beforeend", chatbotHTML);
  }

  setupEventListeners() {
    const toggle = document.getElementById("chatbotToggle");
    const closeBtn = document.getElementById("closeChat");
    const sendBtn = document.getElementById("sendMessage");
    const input = document.getElementById("chatInput");
    const messagesContainer = document.getElementById("chatMessages");

    toggle.addEventListener("click", () => this.toggleChat());
    closeBtn.addEventListener("click", () => this.closeChat());
    sendBtn.addEventListener("click", () => this.sendMessage());

    input.addEventListener("keypress", (e) => {
      if (e.key === "Enter") {
        this.sendMessage();
      }
    });

    // Suggestion buttons
    messagesContainer.addEventListener("click", (e) => {
      if (e.target.classList.contains("suggestion-btn")) {
        const message = e.target.dataset.message;
        this.sendMessage(message);
      }
    });
  }

  toggleChat() {
    const window = document.getElementById("chatbotWindow");
    this.isOpen = !this.isOpen;

    if (this.isOpen) {
      window.classList.add("active");
    } else {
      window.classList.remove("active");
    }
  }

  closeChat() {
    const window = document.getElementById("chatbotWindow");
    window.classList.remove("active");
    this.isOpen = false;
  }

  async sendMessage(message = null) {
    const input = document.getElementById("chatInput");
    const messageText = message || input.value.trim();

    if (!messageText) return;

    // Clear input
    if (!message) input.value = "";

    // Add user message
    this.addMessage(messageText, "user");

    // Show typing indicator
    this.showTypingIndicator();

    try {
      const response = await fetch("/api/smart/chatbot", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          message: messageText,
          location: await this.getUserLocation(),
          user_plants: this.getUserPlants(),
          current_topic: this.getCurrentTopic(),
        }),
      });

      const result = await response.json();

      // Remove typing indicator
      this.removeTypingIndicator();

      if (result.success) {
        this.addMessage(result.response, "bot", result.suggestions);
        this.conversationHistory.push({
          user: messageText,
          bot: result.response,
          timestamp: new Date(),
        });
      } else {
        this.addMessage(
          "I'm having trouble right now. Please try again in a moment.",
          "bot"
        );
      }
    } catch (error) {
      console.error("Chatbot error:", error);
      this.removeTypingIndicator();
      this.addMessage(
        "Sorry, I'm having technical difficulties. Please try again.",
        "bot"
      );
    }
  }

  addMessage(content, sender, suggestions = []) {
    const messagesContainer = document.getElementById("chatMessages");
    const time = new Date().toLocaleTimeString("en-US", {
      hour: "2-digit",
      minute: "2-digit",
    });

    const messageHTML = `
            <div class="message ${sender}">
                <div class="message-content">
                    <p>${content}</p>
                    <div class="message-time">${time}</div>
                    ${
                      suggestions.length > 0
                        ? `
                        <div class="quick-suggestions">
                            ${suggestions
                              .map(
                                (suggestion) =>
                                  `<button class="suggestion-btn" data-message="${suggestion}">${suggestion}</button>`
                              )
                              .join("")}
                        </div>
                    `
                        : ""
                    }
                </div>
            </div>
        `;

    messagesContainer.insertAdjacentHTML("beforeend", messageHTML);
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
  }

  showTypingIndicator() {
    const messagesContainer = document.getElementById("chatMessages");
    const typingHTML = `
            <div class="message bot typing-indicator">
                <div class="message-content">
                    <div class="typing-dots">
                        <span></span><span></span><span></span>
                    </div>
                </div>
            </div>
        `;
    messagesContainer.insertAdjacentHTML("beforeend", typingHTML);
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
  }

  removeTypingIndicator() {
    const typingIndicator = document.querySelector(".typing-indicator");
    if (typingIndicator) {
      typingIndicator.remove();
    }
  }

  async getUserLocation() {
    // Implementation depends on your location service
    return "Unknown";
  }

  getUserPlants() {
    // Get user's plants from localStorage or API
    return [];
  }

  getCurrentTopic() {
    // Determine current conversation topic
    return this.conversationHistory.length > 0 ? "ongoing" : "new";
  }
}

// Initialize Smart Features
const smartFeatures = new SmartFeatures();

// Export for global access
window.smartFeatures = smartFeatures;

// Smart Nursery and Agri Store Functions
document.addEventListener("DOMContentLoaded", function () {
  initializeSmartStore();
});

function initializeSmartStore() {
  setupFilterButtons();
  setupAddToCartButtons();
  setupProductSearch();
  initializeLoadMore();
}

// Filter functionality for both nursery and agri store
function setupFilterButtons() {
  // Nursery filters
  const nurseryFilters = document.querySelectorAll(
    ".nursery-filters .filter-btn"
  );
  nurseryFilters.forEach((btn) => {
    btn.addEventListener("click", () => {
      // Remove active class from all buttons
      nurseryFilters.forEach((b) => b.classList.remove("active"));
      // Add active class to clicked button
      btn.classList.add("active");

      const filter = btn.dataset.filter;
      filterProducts("nursery", filter);
    });
  });

  // Agri store filters
  const storeFilters = document.querySelectorAll(".store-filters .filter-btn");
  storeFilters.forEach((btn) => {
    btn.addEventListener("click", () => {
      // Remove active class from all buttons
      storeFilters.forEach((b) => b.classList.remove("active"));
      // Add active class to clicked button
      btn.classList.add("active");

      const filter = btn.dataset.filter;
      filterProducts("agri", filter);
    });
  });
}

function filterProducts(section, filter) {
  const cards = document.querySelectorAll(
    section === "nursery" ? ".plant-card" : ".agri-card"
  );

  cards.forEach((card) => {
    const category = card.dataset.category || "";
    const categories = category.split(" ");

    if (filter === "all" || categories.includes(filter)) {
      card.style.display = "block";
      // Add fade in animation
      card.style.opacity = "0";
      card.style.transform = "translateY(20px)";

      setTimeout(() => {
        card.style.transition = "all 0.3s ease";
        card.style.opacity = "1";
        card.style.transform = "translateY(0)";
      }, 100);
    } else {
      card.style.display = "none";
    }
  });

  // Update results count
  const visibleCards = Array.from(cards).filter(
    (card) => card.style.display !== "none"
  );

  showNotification(`Found ${visibleCards.length} products`, "success");
}

// Add to cart functionality
function setupAddToCartButtons() {
  const addToCartBtns = document.querySelectorAll(".add-to-cart-btn");

  addToCartBtns.forEach((btn) => {
    btn.addEventListener("click", (e) => {
      e.preventDefault();

      const productId = btn.dataset.plantId || btn.dataset.productId;
      const card = btn.closest(".plant-card, .agri-card");
      const productName = card.querySelector("h3").textContent;
      const price = card.querySelector(".price").textContent;

      addToCart({
        id: productId,
        name: productName,
        price: price,
        image: card.querySelector("img").src,
        type: card.classList.contains("plant-card") ? "plant" : "agri",
      });

      // Visual feedback
      btn.innerHTML = '<i class="fas fa-check"></i> Added!';
      btn.style.background = "var(--success-color)";

      setTimeout(() => {
        btn.innerHTML = '<i class="fas fa-shopping-cart"></i> Add to Cart';
        btn.style.background = "";
      }, 2000);
    });
  });
}

// Cart management
function addToCart(product) {
  let cart = getCart();

  // Check if product already exists
  const existingItem = cart.find((item) => item.id === product.id);

  if (existingItem) {
    existingItem.quantity += 1;
    showNotification(`Increased quantity of ${product.name}`, "success");
  } else {
    cart.push({
      ...product,
      quantity: 1,
      addedAt: new Date().toISOString(),
    });
    showNotification(`${product.name} added to cart!`, "success");
  }

  saveCart(cart);
  updateCartCount();

  // Send to backend
  fetch("/api/cart/add", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      product_id: product.id,
      product_type: product.type,
      quantity: 1,
    }),
  }).catch((error) => {
    console.log("Cart sync failed:", error);
  });
}

function getCart() {
  const cart = localStorage.getItem("grow_mart_cart");
  return cart ? JSON.parse(cart) : [];
}

function saveCart(cart) {
  localStorage.setItem("grow_mart_cart", JSON.stringify(cart));
}

function updateCartCount() {
  const cart = getCart();
  const totalItems = cart.reduce((sum, item) => sum + item.quantity, 0);

  const cartCountElements = document.querySelectorAll(".cart-count");
  cartCountElements.forEach((element) => {
    element.textContent = totalItems;
    if (totalItems > 0) {
      element.style.display = "block";
    }
  });
}

// Product search functionality
function setupProductSearch() {
  const searchInput = document.querySelector("#product-search");
  if (!searchInput) return;

  let searchTimeout;
  searchInput.addEventListener("input", (e) => {
    clearTimeout(searchTimeout);
    searchTimeout = setTimeout(() => {
      const query = e.target.value.toLowerCase().trim();
      searchProducts(query);
    }, 300);
  });
}

function searchProducts(query) {
  const allCards = document.querySelectorAll(".plant-card, .agri-card");

  allCards.forEach((card) => {
    const name = card.querySelector("h3").textContent.toLowerCase();
    const type = card
      .querySelector(".plant-type, .agri-type")
      .textContent.toLowerCase();

    if (query === "" || name.includes(query) || type.includes(query)) {
      card.style.display = "block";
    } else {
      card.style.display = "none";
    }
  });
}

// Load more products functionality
function initializeLoadMore() {
  const loadMoreBtns = document.querySelectorAll(".load-more-section button");

  loadMoreBtns.forEach((btn) => {
    btn.addEventListener("click", (e) => {
      const section = btn.onclick.toString().includes("nursery")
        ? "nursery"
        : "agri";
      loadMoreProducts(section);
    });
  });
}

function loadMoreProducts(section) {
  const btn = event.target;
  const originalText = btn.innerHTML;

  btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Loading...';
  btn.disabled = true;

  // Simulate loading more products
  setTimeout(() => {
    showNotification(`Loaded more ${section} products!`, "success");
    btn.innerHTML = originalText;
    btn.disabled = false;
  }, 1500);
}

// Notification system (if not already defined)
function showNotification(message, type = "info") {
  // Create notification element
  const notification = document.createElement("div");
  notification.className = `notification notification-${type}`;
  notification.innerHTML = `
        <div class="notification-content">
            <i class="fas fa-${
              type === "success"
                ? "check-circle"
                : type === "error"
                ? "exclamation-circle"
                : "info-circle"
            }"></i>
            <span>${message}</span>
        </div>
    `;

  // Add to page
  document.body.appendChild(notification);

  // Animate in
  setTimeout(() => {
    notification.classList.add("show");
  }, 100);

  // Auto remove
  setTimeout(() => {
    notification.classList.remove("show");
    setTimeout(() => {
      if (notification.parentNode) {
        notification.parentNode.removeChild(notification);
      }
    }, 300);
  }, 3000);
}

// Bulk purchase calculator
function calculateBulkDiscount(totalAmount) {
  if (totalAmount >= 25000) return 0.15;
  if (totalAmount >= 10000) return 0.1;
  if (totalAmount >= 5000) return 0.05;
  return 0;
}

// Smart recommendations based on user selections
function getSmartRecommendations(selectedProducts) {
  const recommendations = [];

  selectedProducts.forEach((product) => {
    if (product.type === "plant") {
      // Recommend complementary care products
      recommendations.push({
        reason: `Perfect for ${product.name}`,
        products: ["Organic Fertilizer", "Plant Food", "Watering Can"],
      });
    } else if (product.type === "agri") {
      // Recommend related agricultural products
      recommendations.push({
        reason: `Commonly bought with ${product.name}`,
        products: ["Safety Gloves", "Garden Tools", "Watering System"],
      });
    }
  });

  return recommendations;
}

// Initialize cart count on page load
document.addEventListener("DOMContentLoaded", function () {
  updateCartCount();
});
