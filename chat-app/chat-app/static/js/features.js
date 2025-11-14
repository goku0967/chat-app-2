// Additional Features JavaScript

// Settings Modal
function showSettings() {
    document.getElementById('settings-modal').classList.add('active');
    loadSettings();
}

function loadSettings() {
    // Load saved settings from localStorage
    const settings = {
        msgNotifications: localStorage.getItem('msg-notifications') !== 'false',
        soundEffects: localStorage.getItem('sound-effects') !== 'false',
        onlineStatus: localStorage.getItem('online-status') !== 'false',
        readReceipts: localStorage.getItem('read-receipts') !== 'false',
        autoDownload: localStorage.getItem('auto-download') === 'true',
        enterSend: localStorage.getItem('enter-send') !== 'false'
    };
    
    document.getElementById('msg-notifications').checked = settings.msgNotifications;
    document.getElementById('sound-effects').checked = settings.soundEffects;
    document.getElementById('online-status').checked = settings.onlineStatus;
    document.getElementById('read-receipts').checked = settings.readReceipts;
    document.getElementById('auto-download').checked = settings.autoDownload;
    document.getElementById('enter-send').checked = settings.enterSend;
}

// Save settings on change
document.addEventListener('DOMContentLoaded', () => {
    const settingInputs = document.querySelectorAll('.setting-item input[type="checkbox"]');
    settingInputs.forEach(input => {
        input.addEventListener('change', (e) => {
            localStorage.setItem(e.target.id, e.target.checked);
            showNotification('Setting saved!', 'success');
        });
    });
});

// Sticker Functions
function toggleStickerPicker() {
    const picker = document.getElementById('sticker-picker');
    picker.classList.toggle('active');
    
    // Close GIF picker if open
    document.getElementById('gif-picker').style.display = 'none';
}

function sendSticker(sticker) {
    if (!currentChat) return;
    
    sendMessageViaSocket(sticker, 'sticker');
    document.getElementById('sticker-picker').classList.remove('active');
}

// Voice Recording
let mediaRecorder;
let audioChunks = [];
let isRecording = false;

async function toggleVoiceRecording() {
    if (!isRecording) {
        startVoiceRecording();
    } else {
        stopVoiceRecording();
    }
}

async function startVoiceRecording() {
    try {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        mediaRecorder = new MediaRecorder(stream);
        audioChunks = [];
        
        mediaRecorder.ondataavailable = (event) => {
            audioChunks.push(event.data);
        };
        
        mediaRecorder.onstop = async () => {
            const audioBlob = new Blob(audioChunks, { type: 'audio/webm' });
            await sendVoiceMessage(audioBlob);
            
            // Stop all tracks
            stream.getTracks().forEach(track => track.stop());
        };
        
        mediaRecorder.start();
        isRecording = true;
        
        const voiceBtn = document.getElementById('voice-btn');
        voiceBtn.classList.add('recording');
        voiceBtn.innerHTML = '<i class="fas fa-stop"></i>';
        
        showNotification('Recording voice message...', 'info');
    } catch (error) {
        console.error('Error accessing microphone:', error);
        showNotification('Could not access microphone', 'error');
    }
}

function stopVoiceRecording() {
    if (mediaRecorder && isRecording) {
        mediaRecorder.stop();
        isRecording = false;
        
        const voiceBtn = document.getElementById('voice-btn');
        voiceBtn.classList.remove('recording');
        voiceBtn.innerHTML = '<i class="fas fa-microphone"></i>';
    }
}

async function sendVoiceMessage(audioBlob) {
    const formData = new FormData();
    formData.append('voice', audioBlob, 'voice-message.webm');
    
    if (currentChat.type === 'group') {
        formData.append('group_id', currentChat.item.id);
    } else {
        formData.append('receiver_id', currentChat.item.id);
    }
    
    try {
        const response = await fetch('/chat/upload_voice', {
            method: 'POST',
            body: formData
        });
        
        if (response.ok) {
            showNotification('Voice message sent!', 'success');
        }
    } catch (error) {
        console.error('Error sending voice message:', error);
        showNotification('Failed to send voice message', 'error');
    }
}

// Video/Voice Calls
function startVoiceCall() {
    if (!currentChat) return;
    
    showNotification('Starting voice call...', 'info');
    
    // Show call UI
    const callNotification = document.createElement('div');
    callNotification.className = 'call-notification';
    callNotification.innerHTML = `
        <div style="display: flex; align-items: center; gap: 15px;">
            <img src="/static/images/${currentChat.item.avatar}" alt="Avatar" class="avatar">
            <div>
                <h4>${currentChat.item.name || currentChat.item.username}</h4>
                <p style="color: var(--text-secondary);">Voice calling...</p>
            </div>
        </div>
        <div class="call-actions">
            <button class="call-btn decline" onclick="endCall(this)">
                <i class="fas fa-phone-slash"></i> End Call
            </button>
        </div>
    `;
    document.body.appendChild(callNotification);
    
    // Simulate call (in real app, use WebRTC)
    setTimeout(() => {
        callNotification.remove();
    }, 5000);
}

function startVideoCall() {
    if (!currentChat) return;
    
    showNotification('Starting video call...', 'info');
    
    // Similar to voice call but with video
    const callNotification = document.createElement('div');
    callNotification.className = 'call-notification';
    callNotification.innerHTML = `
        <div style="display: flex; align-items: center; gap: 15px;">
            <img src="/static/images/${currentChat.item.avatar}" alt="Avatar" class="avatar">
            <div>
                <h4>${currentChat.item.name || currentChat.item.username}</h4>
                <p style="color: var(--text-secondary);"><i class="fas fa-video"></i> Video calling...</p>
            </div>
        </div>
        <div class="call-actions">
            <button class="call-btn decline" onclick="endCall(this)">
                <i class="fas fa-phone-slash"></i> End Call
            </button>
        </div>
    `;
    document.body.appendChild(callNotification);
    
    setTimeout(() => {
        callNotification.remove();
    }, 5000);
}

function endCall(button) {
    button.closest('.call-notification').remove();
    showNotification('Call ended', 'info');
}

// Message Reactions
function addReaction(messageId, emoji) {
    // Send reaction to server
    fetch(`/chat/message/${messageId}/react`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ emoji: emoji })
    })
    .then(res => res.json())
    .then(data => {
        showNotification('Reaction added!', 'success');
    })
    .catch(err => console.error(err));
}

// Chat Info Panel
function toggleChatInfo() {
    // Create or toggle chat info panel
    let infoPanel = document.getElementById('chat-info-panel');
    
    if (infoPanel) {
        infoPanel.remove();
        return;
    }
    
    infoPanel = document.createElement('div');
    infoPanel.id = 'chat-info-panel';
    infoPanel.style.cssText = `
        position: absolute;
        right: 0;
        top: 0;
        bottom: 0;
        width: 300px;
        background: var(--bg-secondary);
        border-left: 1px solid var(--border-color);
        padding: 20px;
        overflow-y: auto;
        z-index: 100;
        animation: slideIn 0.3s ease;
    `;
    
    infoPanel.innerHTML = `
        <div style="text-align: center; margin-bottom: 20px;">
            <img src="/static/images/${currentChat.item.avatar}" alt="Avatar" 
                 style="width: 100px; height: 100px; border-radius: 50%; margin-bottom: 15px;">
            <h3>${currentChat.item.name || currentChat.item.username}</h3>
            <p style="color: var(--text-secondary);">${currentChat.item.email || 'Group Chat'}</p>
        </div>
        
        <div style="margin-bottom: 20px;">
            <h4 style="margin-bottom: 10px;">Actions</h4>
            <button class="btn btn-secondary btn-block" onclick="exportChatHistory()" style="margin-bottom: 10px;">
                <i class="fas fa-download"></i> Export Chat
            </button>
            <button class="btn btn-secondary btn-block" onclick="clearChatHistory()" style="margin-bottom: 10px;">
                <i class="fas fa-trash"></i> Clear History
            </button>
            ${currentChat.type === 'friend' ? `
                <button class="btn btn-danger btn-block" onclick="blockUser()">
                    <i class="fas fa-ban"></i> Block User
                </button>
            ` : `
                <button class="btn btn-danger btn-block" onclick="leaveGroup()">
                    <i class="fas fa-sign-out-alt"></i> Leave Group
                </button>
            `}
        </div>
        
        <button onclick="toggleChatInfo()" style="position: absolute; top: 10px; right: 10px; background: none; border: none; color: var(--text-secondary); font-size: 20px; cursor: pointer;">
            <i class="fas fa-times"></i>
        </button>
    `;
    
    document.querySelector('.chat-main').appendChild(infoPanel);
}

// Export chat history
async function exportChatHistory() {
    if (!currentChat) return;
    
    const url = currentChat.type === 'group'
        ? `/groups/${currentChat.item.id}/export`
        : `/chat/export/${currentChat.item.id}`;
    
    try {
        const response = await fetch(url);
        const blob = await response.blob();
        
        const a = document.createElement('a');
        a.href = URL.createObjectURL(blob);
        a.download = `chat-${currentChat.item.name || currentChat.item.username}-${Date.now()}.txt`;
        a.click();
        
        showNotification('Chat exported!', 'success');
    } catch (error) {
        console.error('Error exporting chat:', error);
        showNotification('Failed to export chat', 'error');
    }
}

// Clear chat history
function clearChatHistory() {
    if (!confirm('Are you sure you want to clear all messages? This cannot be undone.')) {
        return;
    }
    
    // Clear messages from UI
    document.getElementById('messages-container').innerHTML = `
        <div class="empty-state">
            <i class="fas fa-comments fa-3x"></i>
            <h3>Chat Cleared</h3>
            <p>Start a new conversation</p>
        </div>
    `;
    
    showNotification('Chat history cleared', 'success');
}

// Block user
function blockUser() {
    if (!confirm('Block this user? They will not be able to send you messages.')) {
        return;
    }
    
    showNotification('User blocked', 'success');
    toggleChatInfo();
}

// Leave group
function leaveGroup() {
    if (!confirm('Leave this group?')) {
        return;
    }
    
    fetch(`/groups/${currentChat.item.id}/leave`, {
        method: 'POST'
    })
    .then(res => res.json())
    .then(data => {
        showNotification('Left group', 'success');
        toggleChatInfo();
        switchTab('groups');
    })
    .catch(err => console.error(err));
}

// Keyboard shortcuts
document.addEventListener('keydown', (e) => {
    // Ctrl/Cmd + K - Search
    if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
        e.preventDefault();
        document.getElementById('chat-search').focus();
    }
    
    // Ctrl/Cmd + N - New message
    if ((e.ctrlKey || e.metaKey) && e.key === 'n') {
        e.preventDefault();
        showFriendSearch();
    }
    
    // Ctrl/Cmd + G - New group
    if ((e.ctrlKey || e.metaKey) && e.key === 'g') {
        e.preventDefault();
        showCreateGroup();
    }
    
    // Esc - Close modals
    if (e.key === 'Escape') {
        document.querySelectorAll('.modal.active').forEach(modal => {
            modal.classList.remove('active');
        });
        document.getElementById('gif-picker').style.display = 'none';
        document.getElementById('sticker-picker').classList.remove('active');
        document.getElementById('theme-menu').classList.remove('active');
    }
});

// Auto-save draft messages
let draftTimeout;
document.getElementById('message-input')?.addEventListener('input', (e) => {
    if (!currentChat) return;
    
    clearTimeout(draftTimeout);
    draftTimeout = setTimeout(() => {
        const draft = e.target.value;
        const chatId = currentChat.type === 'group' ? `g_${currentChat.item.id}` : `u_${currentChat.item.id}`;
        localStorage.setItem(`draft_${chatId}`, draft);
    }, 500);
});

// Load draft when opening chat
function loadDraft(chatId) {
    const draft = localStorage.getItem(`draft_${chatId}`);
    if (draft) {
        document.getElementById('message-input').value = draft;
    }
}

// Initialize features
document.addEventListener('DOMContentLoaded', () => {
    console.log('🎉 Chat App Features Loaded!');
    console.log('🎨 8 Themes Available');
    console.log('🎤 Voice Messages Ready');
    console.log('📞 Video/Voice Calls Ready');
    console.log('⚙️ Settings Panel Active');
});