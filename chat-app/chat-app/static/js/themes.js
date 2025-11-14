// Theme Management
const THEME_KEY = 'chat_app_theme';

// Initialize theme on page load
document.addEventListener('DOMContentLoaded', () => {
    const savedTheme = localStorage.getItem(THEME_KEY) || 'dark';
    applyTheme(savedTheme);
});

function toggleThemeMenu() {
    const menu = document.getElementById('theme-menu');
    menu.classList.toggle('active');
}

function changeTheme(themeName) {
    applyTheme(themeName);
    localStorage.setItem(THEME_KEY, themeName);
    
    // Update active state
    document.querySelectorAll('.theme-option').forEach(option => {
        option.classList.remove('active');
    });
    event.target.closest('.theme-option').classList.add('active');
    
    // Close menu
    document.getElementById('theme-menu').classList.remove('active');
    
    // Show notification
    showNotification(`Theme changed to ${themeName}!`, 'success');
}

function applyTheme(themeName) {
    document.documentElement.setAttribute('data-theme', themeName);
    
    // Update theme option active state
    document.querySelectorAll('.theme-option').forEach(option => {
        option.classList.remove('active');
        if (option.getAttribute('onclick').includes(themeName)) {
            option.classList.add('active');
        }
    });
}

// Close theme menu when clicking outside
document.addEventListener('click', (e) => {
    const themePicker = document.querySelector('.theme-picker');
    const themeMenu = document.getElementById('theme-menu');
    
    if (themeMenu && !themePicker.contains(e.target)) {
        themeMenu.classList.remove('active');
    }
});

// Notification system
function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    notification.className = `flash-message flash-${type}`;
    notification.innerHTML = `
        ${message}
        <button onclick="this.parentElement.remove()">&times;</button>
    `;
    
    let container = document.querySelector('.flash-messages');
    if (!container) {
        container = document.createElement('div');
        container.className = 'flash-messages';
        document.body.appendChild(container);
    }
    
    container.appendChild(notification);
    
    // Auto remove after 3 seconds
    setTimeout(() => {
        notification.remove();
    }, 3000);
}

// Theme presets with custom configurations
const themePresets = {
    dark: {
        name: 'Dark',
        description: 'Classic dark theme',
        icon: '🌙'
    },
    light: {
        name: 'Light',
        description: 'Clean light theme',
        icon: '☀️'
    },
    cyberpunk: {
        name: 'Cyberpunk',
        description: 'Neon futuristic vibes',
        icon: '🌆'
    },
    ocean: {
        name: 'Ocean',
        description: 'Deep blue waters',
        icon: '🌊'
    },
    forest: {
        name: 'Forest',
        description: 'Natural green tones',
        icon: '🌲'
    },
    sunset: {
        name: 'Sunset',
        description: 'Warm evening colors',
        icon: '🌅'
    },
    midnight: {
        name: 'Midnight',
        description: 'Deep night sky',
        icon: '🌌'
    },
    cotton: {
        name: 'Cotton Candy',
        description: 'Soft pastel colors',
        icon: '🍭'
    }
};

// Export theme settings
function exportTheme() {
    const currentTheme = document.documentElement.getAttribute('data-theme') || 'dark';
    const themeData = {
        theme: currentTheme,
        timestamp: new Date().toISOString()
    };
    
    const dataStr = JSON.stringify(themeData, null, 2);
    const dataUri = 'data:application/json;charset=utf-8,' + encodeURIComponent(dataStr);
    
    const exportLink = document.createElement('a');
    exportLink.setAttribute('href', dataUri);
    exportLink.setAttribute('download', 'chat_theme.json');
    exportLink.click();
}

// Import theme settings
function importTheme(file) {
    const reader = new FileReader();
    reader.onload = function(e) {
        try {
            const themeData = JSON.parse(e.target.result);
            if (themeData.theme) {
                changeTheme(themeData.theme);
                showNotification('Theme imported successfully!', 'success');
            }
        } catch (error) {
            showNotification('Invalid theme file', 'error');
        }
    };
    reader.readAsText(file);
}