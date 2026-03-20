// Chatbot functionality for Grow Mart Plant Doctor Bot

document.addEventListener("DOMContentLoaded", function () {
  initializeChatbot();
});

let chatbotState = {
  isOpen: false,
  context: {},
  conversationHistory: [],
};

function initializeChatbot() {
  // Do not initialize the Plant Doctor chatbot on the agricultural products page
  if (
    window.location.pathname.includes("/agricultural") ||
    document.querySelector(".agricultural-products-page")
  ) {
    return;
  }

  const chatbotToggle = document.getElementById("chatbotToggle");
  const chatbotContainer = document.getElementById("chatbotContainer");
  const closeChatbot = document.getElementById("closeChatbot");
  const chatbotInput = document.getElementById("chatbotInput");
  const sendButton = document.getElementById("sendChatbot");

  // Toggle chatbot
  if (chatbotToggle) {
    chatbotToggle.addEventListener("click", toggleChatbot);
  }

  // Close chatbot
  if (closeChatbot) {
    closeChatbot.addEventListener("click", closeChatbotWindow);
  }

  // Send message
  if (sendButton) {
    sendButton.addEventListener("click", sendMessage);
  }

  if (chatbotInput) {
    chatbotInput.addEventListener("keypress", function (e) {
      if (e.key === "Enter") {
        sendMessage();
      }
    });
  }

  // Quick reply buttons
  initializeQuickReplies();

  // Initialize with welcome message
  addBotMessage("👋 Hello! I'm your Plant Doctor Bot. I can help you with:", [
    "Plant Problems",
    "Watering Guide",
    "Soil Suggestions",
    "Pest Solutions",
    "Plant Care Tips",
  ]);
}

function toggleChatbot() {
  const chatbotContainer = document.getElementById("chatbotContainer");
  const chatbotToggle = document.getElementById("chatbotToggle");

  chatbotState.isOpen = !chatbotState.isOpen;

  if (chatbotState.isOpen) {
    chatbotContainer.classList.add("show");
    chatbotToggle.innerHTML = '<i class="fas fa-times"></i>';

    // Auto-focus on input
    setTimeout(() => {
      document.getElementById("chatbotInput")?.focus();
    }, 300);
  } else {
    chatbotContainer.classList.remove("show");
    chatbotToggle.innerHTML = '<i class="fas fa-comment-medical"></i>';
  }
}

function closeChatbotWindow() {
  chatbotState.isOpen = false;
  document.getElementById("chatbotContainer").classList.remove("show");
  document.getElementById("chatbotToggle").innerHTML =
    '<i class="fas fa-comment-medical"></i>';
}

async function sendMessage() {
  const input = document.getElementById("chatbotInput");
  const message = input.value.trim();

  if (!message) return;

  // Add user message to chat
  addUserMessage(message);
  input.value = "";

  // Show typing indicator
  showTypingIndicator();

  try {
    // Send to bot API
    const response = await fetch("/api/chatbot/message", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        message: message,
        context: chatbotState.context,
        history: chatbotState.conversationHistory.slice(-5), // Last 5 messages for context
      }),
    });

    const data = await response.json();

    if (data.success) {
      hideTypingIndicator();

      // Update conversation history
      chatbotState.conversationHistory.push(
        { type: "user", message: message },
        { type: "bot", message: data.response, suggestions: data.suggestions }
      );

      // Update context
      chatbotState.context = { ...chatbotState.context, ...data.context };

      // Add bot response
      addBotMessage(data.response, data.suggestions);

      // Handle special actions
      if (data.action) {
        handleBotAction(data.action);
      }
    } else {
      handleBotError();
    }
  } catch (error) {
    console.error("Chatbot error:", error);
    handleBotError();
  }
}

function addUserMessage(message) {
  const chatBody = document.getElementById("chatbotBody");
  const messageDiv = document.createElement("div");
  messageDiv.className = "chatbot-message user-message";
  messageDiv.innerHTML = `<p>${escapeHtml(message)}</p>`;

  chatBody.appendChild(messageDiv);
  scrollToBottom();
}

function addBotMessage(message, suggestions = []) {
  const chatBody = document.getElementById("chatbotBody");
  const messageDiv = document.createElement("div");
  messageDiv.className = "chatbot-message bot-message";

  let html = `<p>${escapeHtml(message)}</p>`;

  if (suggestions && suggestions.length > 0) {
    html += '<div class="quick-replies">';
    suggestions.forEach((suggestion) => {
      html += `<button class="quick-reply" data-message="${escapeHtml(
        suggestion
      )}">${escapeHtml(suggestion)}</button>`;
    });
    html += "</div>";
  }

  messageDiv.innerHTML = html;
  chatBody.appendChild(messageDiv);

  // Reinitialize quick reply buttons
  initializeQuickReplies();
  scrollToBottom();
}

function showTypingIndicator() {
  const chatBody = document.getElementById("chatbotBody");
  const typingDiv = document.createElement("div");
  typingDiv.className = "chatbot-message bot-message typing-indicator";
  typingDiv.id = "typingIndicator";
  typingDiv.innerHTML = `
        <div class="typing-animation">
            <span></span>
            <span></span>
            <span></span>
        </div>
    `;

  chatBody.appendChild(typingDiv);
  scrollToBottom();
}

function hideTypingIndicator() {
  const typingIndicator = document.getElementById("typingIndicator");
  if (typingIndicator) {
    typingIndicator.remove();
  }
}

function initializeQuickReplies() {
  const quickReplyButtons = document.querySelectorAll(".quick-reply");

  quickReplyButtons.forEach((button) => {
    button.addEventListener("click", function () {
      const message = this.getAttribute("data-message") || this.textContent;
      document.getElementById("chatbotInput").value = message;
      sendMessage();
    });
  });
}

function scrollToBottom() {
  const chatBody = document.getElementById("chatbotBody");
  chatBody.scrollTop = chatBody.scrollHeight;
}

function handleBotError() {
  hideTypingIndicator();
  addBotMessage(
    "Sorry, I'm having trouble understanding. Could you try rephrasing your question?",
    ["Plant Problems", "Watering Help", "Care Instructions", "Talk to Human"]
  );
}

function handleBotAction(action) {
  switch (action.type) {
    case "show_plant_details":
      showPlantDetailsModal(action.plant_id);
      break;
    case "schedule_consultation":
      showConsultationForm(action.service_type);
      break;
    case "show_care_schedule":
      showCareScheduleModal(action.plant_type);
      break;
    case "redirect_to_shop":
      setTimeout(() => {
        window.open(action.url, "_blank");
      }, 1000);
      break;
    case "show_image_upload":
      showImageUploadModal();
      break;
  }
}

// Plant diagnosis with image upload
function showImageUploadModal() {
  const modal = document.createElement("div");
  modal.className = "image-upload-modal";
  modal.innerHTML = `
        <div class="modal-content">
            <div class="modal-header">
                <h3>Upload Plant Image for Diagnosis</h3>
                <button class="modal-close">&times;</button>
            </div>
            <div class="modal-body">
                <div class="upload-area" id="uploadArea">
                    <i class="fas fa-camera fa-3x"></i>
                    <p>Click to upload or drag & drop your plant image</p>
                    <input type="file" id="plantImage" accept="image/*" style="display: none;">
                </div>
                <div class="upload-tips">
                    <h4>Tips for better diagnosis:</h4>
                    <ul>
                        <li>Take clear, well-lit photos</li>
                        <li>Include affected areas (leaves, stems, roots)</li>
                        <li>Show the overall plant condition</li>
                        <li>Multiple angles if possible</li>
                    </ul>
                </div>
            </div>
        </div>
    `;

  document.body.appendChild(modal);

  const uploadArea = modal.querySelector("#uploadArea");
  const fileInput = modal.querySelector("#plantImage");
  const closeBtn = modal.querySelector(".modal-close");

  uploadArea.addEventListener("click", () => fileInput.click());
  fileInput.addEventListener("change", handleImageUpload);
  closeBtn.addEventListener("click", () => document.body.removeChild(modal));

  // Drag & drop functionality
  uploadArea.addEventListener("dragover", (e) => {
    e.preventDefault();
    uploadArea.classList.add("drag-over");
  });

  uploadArea.addEventListener("dragleave", () => {
    uploadArea.classList.remove("drag-over");
  });

  uploadArea.addEventListener("drop", (e) => {
    e.preventDefault();
    uploadArea.classList.remove("drag-over");
    const files = e.dataTransfer.files;
    if (files.length > 0) {
      handleImageFile(files[0]);
    }
  });
}

async function handleImageUpload(e) {
  const file = e.target.files[0];
  if (file) {
    handleImageFile(file);
  }
}

async function handleImageFile(file) {
  if (!file.type.startsWith("image/")) {
    showNotification("Please select an image file", "error");
    return;
  }

  if (file.size > 5 * 1024 * 1024) {
    // 5MB limit
    showNotification("Image size should be less than 5MB", "error");
    return;
  }

  const formData = new FormData();
  formData.append("image", file);

  try {
    showLoading();

    const response = await fetch("/api/plant-diagnosis/image", {
      method: "POST",
      body: formData,
    });

    const data = await response.json();

    if (data.success) {
      // Close upload modal
      const modal = document.querySelector(".image-upload-modal");
      if (modal) document.body.removeChild(modal);

      // Add diagnosis result to chat
      addBotMessage(
        `📸 I've analyzed your plant image. Here's what I found:\n\n${data.diagnosis}`,
        data.suggestions
      );

      // If treatment recommendations exist
      if (data.treatment) {
        setTimeout(() => {
          addBotMessage(
            `💊 **Treatment Recommendations:**\n\n${data.treatment}`,
            ["Order Treatment", "More Questions", "Schedule Consultation"]
          );
        }, 1500);
      }
    } else {
      throw new Error(data.message || "Image analysis failed");
    }
  } catch (error) {
    console.error("Image diagnosis error:", error);
    showNotification("Failed to analyze image. Please try again.", "error");
  } finally {
    hideLoading();
  }
}

// Plant care schedule modal
function showCareScheduleModal(plantType) {
  const modal = document.createElement("div");
  modal.className = "care-schedule-modal";
  modal.innerHTML = `
        <div class="modal-content">
            <div class="modal-header">
                <h3>Care Schedule for ${plantType}</h3>
                <button class="modal-close">&times;</button>
            </div>
            <div class="modal-body" id="careScheduleBody">
                <div class="loading-spinner">
                    <i class="fas fa-spinner fa-spin"></i> Loading care schedule...
                </div>
            </div>
        </div>
    `;

  document.body.appendChild(modal);

  const closeBtn = modal.querySelector(".modal-close");
  closeBtn.addEventListener("click", () => document.body.removeChild(modal));

  // Load care schedule
  loadCareSchedule(plantType, modal.querySelector("#careScheduleBody"));
}

async function loadCareSchedule(plantType, container) {
  try {
    const response = await fetch(
      `/api/plant-care/schedule/${encodeURIComponent(plantType)}`
    );
    const data = await response.json();

    if (data.success) {
      const schedule = data.schedule;
      container.innerHTML = `
                <div class="care-schedule">
                    <div class="schedule-section">
                        <h4><i class="fas fa-tint"></i> Watering</h4>
                        <p><strong>Frequency:</strong> ${schedule.watering.frequency}</p>
                        <p><strong>Amount:</strong> ${schedule.watering.amount}</p>
                        <p><strong>Best Time:</strong> ${schedule.watering.time}</p>
                    </div>
                    
                    <div class="schedule-section">
                        <h4><i class="fas fa-sun"></i> Light</h4>
                        <p><strong>Requirement:</strong> ${schedule.light.requirement}</p>
                        <p><strong>Duration:</strong> ${schedule.light.duration}</p>
                        <p><strong>Notes:</strong> ${schedule.light.notes}</p>
                    </div>
                    
                    <div class="schedule-section">
                        <h4><i class="fas fa-leaf"></i> Fertilizing</h4>
                        <p><strong>Frequency:</strong> ${schedule.fertilizer.frequency}</p>
                        <p><strong>Type:</strong> ${schedule.fertilizer.type}</p>
                        <p><strong>Season:</strong> ${schedule.fertilizer.season}</p>
                    </div>
                    
                    <div class="schedule-section">
                        <h4><i class="fas fa-cut"></i> Pruning</h4>
                        <p><strong>Frequency:</strong> ${schedule.pruning.frequency}</p>
                        <p><strong>Best Time:</strong> ${schedule.pruning.timing}</p>
                        <p><strong>Method:</strong> ${schedule.pruning.method}</p>
                    </div>
                    
                    <div class="schedule-actions">
                        <button class="btn btn-primary" onclick="setupReminders('${plantType}')">
                            <i class="fas fa-bell"></i> Set Up Reminders
                        </button>
                        <button class="btn btn-secondary" onclick="downloadSchedule('${plantType}')">
                            <i class="fas fa-download"></i> Download PDF
                        </button>
                    </div>
                </div>
            `;
    } else {
      throw new Error(data.message || "Failed to load schedule");
    }
  } catch (error) {
    console.error("Care schedule error:", error);
    container.innerHTML = `
            <div class="error-message">
                <p>Sorry, couldn't load the care schedule. Please try again later.</p>
            </div>
        `;
  }
}

// Consultation form
function showConsultationForm(serviceType = "general") {
  const modal = document.createElement("div");
  modal.className = "consultation-modal";
  modal.innerHTML = `
        <div class="modal-content">
            <div class="modal-header">
                <h3>Schedule Plant Consultation</h3>
                <button class="modal-close">&times;</button>
            </div>
            <div class="modal-body">
                <form id="consultationForm">
                    <div class="form-group">
                        <label>Full Name *</label>
                        <input type="text" name="name" required>
                    </div>
                    
                    <div class="form-group">
                        <label>Phone Number *</label>
                        <input type="tel" name="phone" required>
                    </div>
                    
                    <div class="form-group">
                        <label>Email *</label>
                        <input type="email" name="email" required>
                    </div>
                    
                    <div class="form-group">
                        <label>Consultation Type *</label>
                        <select name="consultation_type" required>
                            <option value="plant-diagnosis">Plant Diagnosis</option>
                            <option value="garden-design">Garden Design</option>
                            <option value="plant-care">Plant Care Guidance</option>
                            <option value="pest-control">Pest Control</option>
                            <option value="general">General Consultation</option>
                        </select>
                    </div>
                    
                    <div class="form-group">
                        <label>Preferred Date *</label>
                        <input type="date" name="preferred_date" required min="${
                          new Date().toISOString().split("T")[0]
                        }">
                    </div>
                    
                    <div class="form-group">
                        <label>Preferred Time *</label>
                        <select name="preferred_time" required>
                            <option value="09:00">9:00 AM</option>
                            <option value="10:00">10:00 AM</option>
                            <option value="11:00">11:00 AM</option>
                            <option value="14:00">2:00 PM</option>
                            <option value="15:00">3:00 PM</option>
                            <option value="16:00">4:00 PM</option>
                            <option value="17:00">5:00 PM</option>
                        </select>
                    </div>
                    
                    <div class="form-group">
                        <label>Describe your plant issue or requirements</label>
                        <textarea name="description" rows="4" placeholder="Please describe your plant problems or what kind of consultation you need..."></textarea>
                    </div>
                    
                    <div class="form-actions">
                        <button type="submit" class="btn btn-primary">
                            <i class="fas fa-calendar-check"></i> Schedule Consultation
                        </button>
                    </div>
                </form>
            </div>
        </div>
    `;

  document.body.appendChild(modal);

  const form = modal.querySelector("#consultationForm");
  const closeBtn = modal.querySelector(".modal-close");

  form.addEventListener("submit", handleConsultationSubmit);
  closeBtn.addEventListener("click", () => document.body.removeChild(modal));

  // Set default consultation type if provided
  if (serviceType !== "general") {
    const typeSelect = form.querySelector('select[name="consultation_type"]');
    typeSelect.value = serviceType;
  }
}

async function handleConsultationSubmit(e) {
  e.preventDefault();

  const formData = new FormData(e.target);
  const data = Object.fromEntries(formData);

  try {
    showLoading();

    const response = await fetch("/api/consultation/schedule", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(data),
    });

    const result = await response.json();

    if (result.success) {
      // Close modal
      const modal = document.querySelector(".consultation-modal");
      if (modal) document.body.removeChild(modal);

      // Add confirmation to chat
      addBotMessage(
        `✅ Great! I've scheduled your consultation for ${data.preferred_date} at ${data.preferred_time}. You'll receive a confirmation via WhatsApp and email shortly.\n\nConsultation ID: ${result.consultation_id}`,
        ["My Appointments", "Reschedule", "More Questions"]
      );

      showNotification("Consultation scheduled successfully!", "success");
    } else {
      throw new Error(result.message || "Scheduling failed");
    }
  } catch (error) {
    console.error("Consultation scheduling error:", error);
    showNotification(
      "Failed to schedule consultation. Please try again.",
      "error"
    );
  } finally {
    hideLoading();
  }
}

// Utility functions
function escapeHtml(text) {
  const div = document.createElement("div");
  div.textContent = text;
  return div.innerHTML;
}

// Setup reminders function (called from modal)
window.setupReminders = function (plantType) {
  const modal = document.querySelector(".care-schedule-modal");
  if (modal) document.body.removeChild(modal);

  addBotMessage(
    `I'll help you set up care reminders for your ${plantType}. What's your WhatsApp number?`,
    ["Skip Reminders", "Use Different Method"]
  );
};

// Download schedule function
window.downloadSchedule = async function (plantType) {
  try {
    const response = await fetch(
      `/api/plant-care/schedule/${encodeURIComponent(plantType)}/pdf`
    );
    const blob = await response.blob();

    const url = window.URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `${plantType}-care-schedule.pdf`;
    document.body.appendChild(a);
    a.click();
    window.URL.revokeObjectURL(url);
    document.body.removeChild(a);

    showNotification("Care schedule downloaded!", "success");
  } catch (error) {
    console.error("Download error:", error);
    showNotification("Download failed. Please try again.", "error");
  }
};
