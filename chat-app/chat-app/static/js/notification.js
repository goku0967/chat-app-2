// Notification System JavaScript

let notificationCount = 0;

// Load notifications
async function loadNotifications() {
    try {
        const response = await fetch('/notifications/list?limit=20');
        const data = await response.json();
        
        displayNotifications(data.notifications);
        updateNotificationBadge(data.unread_count);
    } catch (error) {
        console.error('Error loading notifications:', error);
    }
}

// Display notifications
function displayNotifications(notifications) {
    const container = document.getElementById('notifications-list');
    if (!container) return;
    
    container.innerHTML = '';
    
    if (notifications.length === 0) {
        container.innerHTML = `
            <div class="empty-state">
                <i class="fas fa-bell fa-2x"></i>
                <p>No notifications</p>
            </div>
        `;
        return;
    }
    
    notifications.forEach(notif => {
        const div = document.createElement('div');
        div.className = `notification-item ${notif.is_read ? '' : 'unread'}`;
        div.onclick = () => handleNotificationClick(notif);
        
        div.innerHTML = `
            <div class="notification-icon">
                <i class="fas ${notif.icon}"></i>
            </div>
            <div class="notification-content">
                <h4>${notif.title}</h4>
                <p>${notif.content}</p>
                <small>${notif.time_ago}</small>
            </div>
            <button class="notification-close" onclick="deleteNotification(${notif.id}, event)">
                <i class="fas fa-times"></i>
            </button>
        `;
        
        container.appendChild(div);
    });
}

// Handle notification click
async function handleNotificationClick(notif) {
    // Mark as read
    await fetch(`/notifications/${notif.id}/read`, { method: 'POST' });
    
    // Navigate to link if exists
    if (notif.link) {
        window.location.href = notif.link;
    }
    
    // Reload notifications
    loadNotifications();
}

// Delete notification
async function deleteNotification(notifId, event) {
    event.stopPropagation();
    
    try {
        await fetch(`/notifications/${notifId}`, { method: 'DELETE' });
        loadNotifications();
    } catch (error) {
        console.error('Error deleting notification:', error);
    }
}

// Update badge
function updateNotificationBadge(count) {
    const badge = document.getElementById('notification-badge');
    if (badge) {
        badge.textContent = count;
        badge.style.display = count > 0 ? 'flex' : 'none';
    }
    notificationCount = count;
}

// Mark all as read
async function markAllNotificationsRead() {
    try {
        await fetch('/notifications/mark_all_read', { method: 'POST' });
        loadNotifications();
        showNotification('All marked as read', 'success');
    } catch (error) {
        console.error('Error marking as read:', error);
    }
}

// Toggle notifications panel
function toggleNotificationsPanel() {
    const panel = document.getElementById('notifications-panel');
    if (panel) {
        panel.classList.toggle('active');
        if (panel.classList.contains('active')) {
            loadNotifications();
        }
    }
}

// Listen for new notifications via Socket.IO
if (typeof socket !== 'undefined') {
    socket.on('new_notification', (data) => {
        notificationCount++;
        updateNotificationBadge(notificationCount);
        
        // Show toast
        showNotification(data.title, 'info');
        
        // Play sound
        playNotificationSound();
    });
}

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    loadNotifications();
    
    // Reload every 30 seconds
    setInterval(loadNotifications, 30000);
});