// Theme switching functionality for Grow Mart

document.addEventListener('DOMContentLoaded', function() {
    initializeTheme();
    initializeSeasonalThemes();
});

// Theme management
function initializeTheme() {
    const themeToggle = document.getElementById('themeToggle');
    const themeIcon = document.getElementById('themeIcon');
    const html = document.documentElement;
    
    // Get saved theme or default to light
    const savedTheme = localStorage.getItem('grow-mart-theme') || 'light';
    setTheme(savedTheme);
    
    // Theme toggle button click
    if (themeToggle) {
        themeToggle.addEventListener('click', function() {
            const currentTheme = html.getAttribute('data-theme');
            const newTheme = currentTheme === 'light' ? 'dark' : 'light';
            setTheme(newTheme);
        });
    }
    
    // System theme preference detection
    if (window.matchMedia) {
        const mediaQuery = window.matchMedia('(prefers-color-scheme: dark)');
        
        // Check if user hasn't manually set a theme
        if (!localStorage.getItem('grow-mart-theme')) {
            setTheme(mediaQuery.matches ? 'dark' : 'light');
        }
        
        // Listen for system theme changes
        mediaQuery.addEventListener('change', function(e) {
            if (!localStorage.getItem('grow-mart-theme-manual')) {
                setTheme(e.matches ? 'dark' : 'light');
            }
        });
    }
    
    function setTheme(theme) {
        html.setAttribute('data-theme', theme);
        localStorage.setItem('grow-mart-theme', theme);
        
        // Update theme toggle icon
        if (themeIcon) {
            if (theme === 'dark') {
                themeIcon.className = 'fas fa-sun';
                themeToggle.setAttribute('aria-label', 'Switch to light theme');
            } else {
                themeIcon.className = 'fas fa-moon';
                themeToggle.setAttribute('aria-label', 'Switch to dark theme');
            }
        }
        
        // Update meta theme-color for mobile browsers
        updateMetaThemeColor(theme);
        
        // Dispatch theme change event
        window.dispatchEvent(new CustomEvent('themeChanged', { detail: theme }));
        
        console.log(`Theme switched to: ${theme}`);
    }
    
    function updateMetaThemeColor(theme) {
        let metaThemeColor = document.querySelector('meta[name="theme-color"]');
        
        if (!metaThemeColor) {
            metaThemeColor = document.createElement('meta');
            metaThemeColor.name = 'theme-color';
            document.head.appendChild(metaThemeColor);
        }
        
        const themeColors = {
            light: '#4CAF50',
            dark: '#1E1E1E'
        };
        
        metaThemeColor.content = themeColors[theme];
    }
    
    // Manual theme override
    window.setThemeManually = function(theme) {
        localStorage.setItem('grow-mart-theme-manual', 'true');
        setTheme(theme);
    };
    
    // Reset to system preference
    window.resetToSystemTheme = function() {
        localStorage.removeItem('grow-mart-theme-manual');
        localStorage.removeItem('grow-mart-theme');
        
        if (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches) {
            setTheme('dark');
        } else {
            setTheme('light');
        }
    };
}

// Seasonal theme management
function initializeSeasonalThemes() {
    const currentMonth = new Date().getMonth();
    let seasonalTheme = '';
    
    // Determine season based on month (Northern Hemisphere)
    if (currentMonth >= 2 && currentMonth <= 4) {
        seasonalTheme = 'spring';
    } else if (currentMonth >= 5 && currentMonth <= 7) {
        seasonalTheme = 'summer';
    } else if (currentMonth >= 8 && currentMonth <= 10) {
        seasonalTheme = 'autumn';
    } else {
        seasonalTheme = 'winter';
    }
    
    // Apply seasonal theme
    document.body.classList.add(`${seasonalTheme}-theme`);
    
    // Optional: Update seasonal content
    updateSeasonalContent(seasonalTheme);
    
    console.log(`Seasonal theme applied: ${seasonalTheme}`);
}

// Update content based on season
function updateSeasonalContent(season) {
    const seasonalMessages = {
        spring: {
            heroMessage: "Spring is here! Perfect time to start your garden 🌱",
            tip: "Plant your spring vegetables and flowers now!",
            offer: "🌸 Spring Special: 20% off on all flowering plants!"
        },
        summer: {
            heroMessage: "Beat the summer heat with our hardy plants ☀️",
            tip: "Remember to water your plants early morning or late evening.",
            offer: "🌞 Summer Care: Free irrigation consultation with every purchase!"
        },
        autumn: {
            heroMessage: "Autumn harvest time! Prepare for winter 🍂",
            tip: "Perfect time to plant bulbs for next spring!",
            offer: "🍁 Autumn Collection: Seasonal plants at special prices!"
        },
        winter: {
            heroMessage: "Keep your indoor garden thriving this winter ❄️",
            tip: "Move sensitive plants indoors and reduce watering.",
            offer: "❄️ Winter Care: Indoor plant care kits now available!"
        }
    };
    
    const seasonalBanner = document.getElementById('seasonalBanner');
    if (seasonalBanner) {
        const content = seasonalMessages[season];
        seasonalBanner.innerHTML = `
            <div class="seasonal-content">
                <h3>${content.heroMessage}</h3>
                <p>${content.tip}</p>
                <div class="seasonal-offer">${content.offer}</div>
            </div>
        `;
    }
}

// Theme-aware animations and transitions
function initializeThemeAwareAnimations() {
    const prefersReducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
    
    if (!prefersReducedMotion.matches) {
        // Add smooth transitions when theme changes
        window.addEventListener('themeChanged', function(e) {
            const theme = e.detail;
            
            // Add theme transition class
            document.body.classList.add('theme-transitioning');
            
            // Remove transition class after animation
            setTimeout(() => {
                document.body.classList.remove('theme-transitioning');
            }, 300);
            
            // Update any theme-specific animations
            updateThemeAnimations(theme);
        });
    }
}

function updateThemeAnimations(theme) {
    const animatedElements = document.querySelectorAll('.theme-animated');
    
    animatedElements.forEach(element => {
        element.classList.remove('light-animation', 'dark-animation');
        element.classList.add(`${theme}-animation`);
    });
}

// High contrast theme support
function initializeHighContrastSupport() {
    const highContrastQuery = window.matchMedia('(prefers-contrast: high)');
    
    function updateHighContrast(matches) {
        if (matches) {
            document.documentElement.classList.add('high-contrast');
        } else {
            document.documentElement.classList.remove('high-contrast');
        }
    }
    
    updateHighContrast(highContrastQuery.matches);
    highContrastQuery.addEventListener('change', e => updateHighContrast(e.matches));
}

// Color customization
function initializeColorCustomization() {
    const colorPickers = document.querySelectorAll('.color-picker');
    
    colorPickers.forEach(picker => {
        picker.addEventListener('change', function() {
            const property = this.getAttribute('data-css-property');
            const value = this.value;
            
            document.documentElement.style.setProperty(property, value);
            
            // Save custom color
            localStorage.setItem(`custom-${property}`, value);
        });
    });
    
    // Load saved custom colors
    loadCustomColors();
}

function loadCustomColors() {
    const customColors = [
        '--primary-color',
        '--secondary-color',
        '--accent-color'
    ];
    
    customColors.forEach(property => {
        const savedColor = localStorage.getItem(`custom-${property}`);
        if (savedColor) {
            document.documentElement.style.setProperty(property, savedColor);
        }
    });
}

// Theme presets
const themePresets = {
    nature: {
        '--primary-color': '#4CAF50',
        '--secondary-color': '#8BC34A',
        '--accent-color': '#FF7043'
    },
    ocean: {
        '--primary-color': '#2196F3',
        '--secondary-color': '#03DAC6',
        '--accent-color': '#FF9800'
    },
    sunset: {
        '--primary-color': '#FF7043',
        '--secondary-color': '#FFC107',
        '--accent-color': '#E91E63'
    },
    forest: {
        '--primary-color': '#4CAF50',
        '--secondary-color': '#795548',
        '--accent-color': '#FF5722'
    }
};

function applyThemePreset(presetName) {
    const preset = themePresets[presetName];
    
    if (preset) {
        Object.entries(preset).forEach(([property, value]) => {
            document.documentElement.style.setProperty(property, value);
            localStorage.setItem(`custom-${property}`, value);
        });
        
        localStorage.setItem('theme-preset', presetName);
        showNotification(`${presetName.charAt(0).toUpperCase() + presetName.slice(1)} theme applied!`, 'success');
    }
}

// Auto theme switching based on time
function initializeAutoThemeSwitch() {
    const autoThemeEnabled = localStorage.getItem('auto-theme-enabled') === 'true';
    
    if (autoThemeEnabled) {
        const currentHour = new Date().getHours();
        const isDayTime = currentHour >= 6 && currentHour < 18;
        
        setThemeManually(isDayTime ? 'light' : 'dark');
    }
}

function enableAutoTheme() {
    localStorage.setItem('auto-theme-enabled', 'true');
    initializeAutoThemeSwitch();
    
    // Set up hourly check
    setInterval(() => {
        if (localStorage.getItem('auto-theme-enabled') === 'true') {
            initializeAutoThemeSwitch();
        }
    }, 3600000); // Check every hour
}

function disableAutoTheme() {
    localStorage.removeItem('auto-theme-enabled');
}

// Theme accessibility features
function initializeThemeAccessibility() {
    // Add keyboard shortcuts for theme switching
    document.addEventListener('keydown', function(e) {
        // Ctrl + Alt + T to toggle theme
        if (e.ctrlKey && e.altKey && e.key === 't') {
            e.preventDefault();
            document.getElementById('themeToggle')?.click();
        }
        
        // Ctrl + Alt + H for high contrast
        if (e.ctrlKey && e.altKey && e.key === 'h') {
            e.preventDefault();
            document.documentElement.classList.toggle('high-contrast');
        }
    });
    
    // Announce theme changes to screen readers
    window.addEventListener('themeChanged', function(e) {
        const announcement = document.createElement('div');
        announcement.setAttribute('aria-live', 'polite');
        announcement.setAttribute('aria-atomic', 'true');
        announcement.style.position = 'absolute';
        announcement.style.left = '-10000px';
        announcement.textContent = `Theme changed to ${e.detail} mode`;
        
        document.body.appendChild(announcement);
        
        setTimeout(() => {
            document.body.removeChild(announcement);
        }, 1000);
    });
}

// Initialize all theme-related functionality
document.addEventListener('DOMContentLoaded', function() {
    initializeThemeAwareAnimations();
    initializeHighContrastSupport();
    initializeColorCustomization();
    initializeAutoThemeSwitch();
    initializeThemeAccessibility();
});

// Export theme functions
window.GrowMartTheme = {
    setThemeManually,
    resetToSystemTheme,
    applyThemePreset,
    enableAutoTheme,
    disableAutoTheme
};