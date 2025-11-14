// Advanced Features JavaScript

// ============================================
// STATUS UPDATES (WhatsApp Stories)
// ============================================

function showStatusModal() {
    const modal = document.createElement('div');
    modal.className = 'modal active';
    modal.id = 'status-modal';
    modal.innerHTML = `
        <div class="modal-content">
            <div class="modal-header">
                <h3><i class="fas fa-plus-circle"></i> Create Status</h3>
                <button onclick="closeModal('status-modal')">
                    <i class="fas fa-times"></i>
                </button>
            </div>
            <div class="modal-body">
                <div class="status-creator">
                    <div class="status-preview" id="status-preview">
                        <textarea id="status-text" placeholder="What's on your mind?" maxlength="200"></textarea>
                    </div>
                    
                    <div class="status-options">
                        <h4>Background Color</h4>
                        <div class="color-picker">
                            <div class="color-option" style="background: #7289da;" onclick="setStatusBg('#7289da')"></div>
                            <div class="color-option" style="background: #ff6b6b;" onclick="setStatusBg('#ff6b6b')"></div>
                            <div class="color-option" style="background: #4ecdc4;" onclick="setStatusBg('#4ecdc4')"></div>
                            <div class="color-option" style="background: #2ecc71;" onclick="setStatusBg('#2ecc71')"></div>
                            <div class="color-option" style="background: #f39c12;" onclick="setStatusBg('#f39c12')"></div>
                            <div class="color-option" style="background: #9b59b6;" onclick="setStatusBg('#9b59b6')"></div>
                        </div>
                        
                        <h4>Font Style</h4>
                        <select id="font-style" onchange="updateStatusPreview()">
                            <option value="normal">Normal</option>
                            <option value="bold">Bold</option>
                            <option value="italic">Italic</option>
                        </select>
                    </div>
                    
                    <button class="btn btn-primary btn-block" onclick="postStatus()">
                        <i class="fas fa-paper-plane"></i> Post Status
                    </button>
                </div>
            </div>
        </div>
    `;
    document.body.appendChild(modal);
    
    document.getElementById('status-text').addEventListener('input', updateStatusPreview);
}

let currentStatusBg = '#7289da';

function setStatusBg(color) {
    currentStatusBg = color;
    document.getElementById('status-preview').style.background = color;
}

function updateStatusPreview() {
    const text = document.getElementById('status-text');
    const fontStyle = document.getElementById('font-style').value;
    
    text.style.fontWeight = fontStyle === 'bold' ? 'bold' : 'normal';
    text.style.fontStyle = fontStyle === 'italic' ? 'italic' : 'normal';
}

async function postStatus() {
    const text = document.getElementById('status-text').value.trim();
    const fontStyle = document.getElementById('font-style').value;
    
    if (!text) {
        showNotification('Please enter some text', 'error');
        return;
    }
    
    try {
        const response = await fetch('/status/create', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                content: text,
                background_color: currentStatusBg,
                font_style: fontStyle
            })
        });
        
        if (response.ok) {
            showNotification('Status posted! Expires in 24h', 'success');
            closeModal('status-modal');
            loadFriendsStatus();
        }
    } catch (error) {
        console.error('Error posting status:', error);
        showNotification('Failed to post status', 'error');
    }
}

async function loadFriendsStatus() {
    try {
        const response = await fetch('/status/friends');
        const data = await response.json();
        
        displayStatusUpdates(data.statuses);
    } catch (error) {
        console.error('Error loading statuses:', error);
    }
}

function displayStatusUpdates(statuses) {
    const container = document.getElementById('status-container');
    if (!container) return;
    
    container.innerHTML = '';
    
    Object.entries(statuses).forEach(([userId, userStatuses]) => {
        const statusCircle = document.createElement('div');
        statusCircle.className = 'status-circle';
        statusCircle.onclick = () => viewStatus(userStatuses);
        
        const user = userStatuses[0];
        statusCircle.innerHTML = `
            <img src="/static/images/${user.user_avatar}" alt="Avatar">
            <div class="status-ring"></div>
            <span>${user.username}</span>
        `;
        
        container.appendChild(statusCircle);
    });
}

function viewStatus(statuses) {
    let currentIndex = 0;
    
    const viewer = document.createElement('div');
    viewer.className = 'status-viewer';
    viewer.innerHTML = `
        <div class="status-viewer-content">
            <div class="status-viewer-header">
                <img src="/static/images/${statuses[0].user_avatar}" alt="Avatar" class="avatar">
                <div>
                    <h4>${statuses[0].username}</h4>
                    <small>${formatTimeAgo(statuses[0].created_at)}</small>
                </div>
                <button onclick="this.closest('.status-viewer').remove()">
                    <i class="fas fa-times"></i>
                </button>
            </div>
            
            <div class="status-viewer-body" id="status-body" style="background: ${statuses[0].background_color}">
                <p style="font-style: ${statuses[0].font_style}">${statuses[0].content}</p>
            </div>
            
            <div class="status-progress">
                ${statuses.map((_, i) => `<div class="progress-bar ${i === 0 ? 'active' : ''}"></div>`).join('')}
            </div>
        </div>
    `;
    
    document.body.appendChild(viewer);
    
    // Auto-advance or click to next
    viewer.addEventListener('click', () => {
        currentIndex++;
        if (currentIndex >= statuses.length) {
            viewer.remove();
        } else {
            showStatusAtIndex(statuses, currentIndex);
        }
    });
    
    // Mark as viewed
    fetch(`/status/${statuses[0].id}`, { method: 'GET' });
}

// ============================================
// POLLS
// ============================================

function showCreatePoll() {
    const modal = document.createElement('div');
    modal.className = 'modal active';
    modal.id = 'poll-modal';
    modal.innerHTML = `
        <div class="modal-content">
            <div class="modal-header">
                <h3><i class="fas fa-poll"></i> Create Poll</h3>
                <button onclick="closeModal('poll-modal')">
                    <i class="fas fa-times"></i>
                </button>
            </div>
            <div class="modal-body">
                <input type="text" id="poll-question" placeholder="Ask a question..." class="form-control" style="margin-bottom: 15px;">
                
                <div id="poll-options">
                    <input type="text" class="poll-option-input" placeholder="Option 1">
                    <input type="text" class="poll-option-input" placeholder="Option 2">
                </div>
                
                <button class="btn btn-secondary" onclick="addPollOption()">
                    <i class="fas fa-plus"></i> Add Option
                </button>
                
                <div style="margin: 15px 0;">
                    <label>
                        <input type="checkbox" id="allow-multiple"> Allow multiple choices
                    </label>
                </div>
                
                <button class="btn btn-primary btn-block" onclick="createPoll()">
                    <i class="fas fa-check"></i> Create Poll
                </button>
            </div>
        </div>
    `;
    document.body.appendChild(modal);
}

function addPollOption() {
    const container = document.getElementById('poll-options');
    const optionCount = container.children.length + 1;
    
    const input = document.createElement('input');
    input.type = 'text';
    input.className = 'poll-option-input';
    input.placeholder = `Option ${optionCount}`;
    
    container.appendChild(input);
}

async function createPoll() {
    const question = document.getElementById('poll-question').value.trim();
    const optionInputs = document.querySelectorAll('.poll-option-input');
    const options = Array.from(optionInputs)
        .map(input => input.value.trim())
        .filter(val => val.length > 0);
    
    const allowMultiple = document.getElementById('allow-multiple').checked;
    
    if (!question) {
        showNotification('Please enter a question', 'error');
        return;
    }
    
    if (options.length < 2) {
        showNotification('Please add at least 2 options', 'error');
        return;
    }
    
    try {
        const response = await fetch('/polls/create', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                question: question,
                options: options,
                group_id: currentChat?.type === 'group' ? currentChat.item.id : null,
                allow_multiple: allowMultiple
            })
        });
        
        if (response.ok) {
            showNotification('Poll created!', 'success');
            closeModal('poll-modal');
            
            const data = await response.json();
            displayPoll(data.poll);
        }
    } catch (error) {
        console.error('Error creating poll:', error);
        showNotification('Failed to create poll', 'error');
    }
}

function displayPoll(poll) {
    const pollDiv = document.createElement('div');
    pollDiv.className = 'poll-container';
    pollDiv.innerHTML = `
        <div class="poll-question">
            <i class="fas fa-poll"></i> ${poll.question}
        </div>
        <div class="poll-options">
            ${poll.options.map(option => `
                <div class="poll-option" onclick="votePoll(${poll.id}, ${option.id})">
                    <div class="poll-option-text">${option.text}</div>
                    <div class="poll-option-bar" style="width: ${calculatePercentage(option.votes, poll.total_votes)}%"></div>
                    <div class="poll-option-votes">${option.votes} votes (${calculatePercentage(option.votes, poll.total_votes)}%)</div>
                </div>
            `).join('')}
        </div>
        <div class="poll-footer">
            <small>${poll.total_votes} total votes</small>
        </div>
    `;
    
    const container = document.getElementById('messages-container');
    container.appendChild(pollDiv);
}

async function votePoll(pollId, optionId) {
    try {
        const response = await fetch(`/polls/${pollId}/vote`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ option_ids: [optionId] })
        });
        
        if (response.ok) {
            showNotification('Vote recorded!', 'success');
            const data = await response.json();
            // Update poll display
            updatePollDisplay(data.poll);
        }
    } catch (error) {
        console.error('Error voting:', error);
    }
}

function calculatePercentage(votes, total) {
    return total === 0 ? 0 : Math.round((votes / total) * 100);
}

// ============================================
// MESSAGE REACTIONS
// ============================================

function showReactionPicker(messageId) {
    const reactions = ['❤️', '👍', '😂', '😮', '😢', '😡', '🎉', '🔥'];
    
    const picker = document.createElement('div');
    picker.className = 'reaction-picker-popup';
    picker.innerHTML = reactions.map(emoji => 
        `<span class="reaction-emoji" onclick="addMessageReaction(${messageId}, '${emoji}')">${emoji}</span>`
    ).join('');
    
    document.body.appendChild(picker);
    
    // Position near click
    const messageEl = document.querySelector(`[data-message-id="${messageId}"]`);
    if (messageEl) {
        const rect = messageEl.getBoundingClientRect();
        picker.style.top = rect.top + 'px';
        picker.style.left = rect.right + 'px';
    }
    
    // Close on outside click
    setTimeout(() => {
        document.addEventListener('click', () => picker.remove(), { once: true });
    }, 100);
}

async function addMessageReaction(messageId, emoji) {
    try {
        const response = await fetch(`/polls/react/${messageId}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ emoji: emoji })
        });
        
        if (response.ok) {
            showNotification('Reaction added!', 'success');
            loadMessageReactions(messageId);
        }
    } catch (error) {
        console.error('Error adding reaction:', error);
    }
}

async function loadMessageReactions(messageId) {
    try {
        const response = await fetch(`/polls/reactions/${messageId}`);
        const data = await response.json();
        
        displayReactions(messageId, data.reactions);
    } catch (error) {
        console.error('Error loading reactions:', error);
    }
}

function displayReactions(messageId, reactions) {
    const messageEl = document.querySelector(`[data-message-id="${messageId}"]`);
    if (!messageEl) return;
    
    let reactionsDiv = messageEl.querySelector('.message-reactions');
    if (!reactionsDiv) {
        reactionsDiv = document.createElement('div');
        reactionsDiv.className = 'message-reactions';
        messageEl.querySelector('.message-content').appendChild(reactionsDiv);
    }
    
    reactionsDiv.innerHTML = Object.entries(reactions).map(([emoji, users]) => `
        <span class="reaction" title="${users.map(u => u.username).join(', ')}">
            ${emoji} ${users.length}
        </span>
    `).join('');
}

// ============================================
// GLOBAL SEARCH
// ============================================

function showGlobalSearch() {
    const searchModal = document.createElement('div');
    searchModal.className = 'modal active';
    searchModal.id = 'global-search-modal';
    searchModal.innerHTML = `
        <div class="modal-content" style="max-width: 700px;">
            <div class="modal-header">
                <h3><i class="fas fa-search"></i> Search Everything</h3>
                <button onclick="closeModal('global-search-modal')">
                    <i class="fas fa-times"></i>
                </button>
            </div>
            <div class="modal-body">
                <input type="text" id="global-search-input" placeholder="Search users, groups, messages..." 
                       class="form-control" style="margin-bottom: 20px;">
                
                <div id="search-results">
                    <div class="empty-state">
                        <i class="fas fa-search fa-2x"></i>
                        <p>Start typing to search...</p>
                    </div>
                </div>
            </div>
        </div>
    `;
    document.body.appendChild(searchModal);
    
    const input = document.getElementById('global-search-input');
    input.focus();
    
    let searchTimeout;
    input.addEventListener('input', (e) => {
        clearTimeout(searchTimeout);
        searchTimeout = setTimeout(() => performGlobalSearch(e.target.value), 300);
    });
}

async function performGlobalSearch(query) {
    if (query.length < 2) return;
    
    try {
        const response = await fetch(`/search/global?q=${encodeURIComponent(query)}`);
        const data = await response.json();
        
        displayGlobalSearchResults(data);
    } catch (error) {
        console.error('Search error:', error);
    }
}

function displayGlobalSearchResults(data) {
    const container = document.getElementById('search-results');
    
    if (data.total === 0) {
        container.innerHTML = `
            <div class="empty-state">
                <i class="fas fa-search fa-2x"></i>
                <p>No results found</p>
            </div>
        `;
        return;
    }
    
    let html = '';
    
    if (data.users.length > 0) {
        html += '<h4>Users</h4>';
        data.users.forEach(user => {
            html += `
                <div class="search-result-item" onclick="openUserProfile(${user.id})">
                    <img src="/static/images/${user.avatar}" alt="Avatar" class="avatar">
                    <div>
                        <strong>${user.username}</strong>
                        <small>${user.email}</small>
                    </div>
                </div>
            `;
        });
    }
    
    if (data.groups.length > 0) {
        html += '<h4>Groups</h4>';
        data.groups.forEach(group => {
            html += `
                <div class="search-result-item" onclick="openGroup(${group.id})">
                    <i class="fas fa-users"></i>
                    <div>
                        <strong>${group.name}</strong>
                        <small>${group.member_count} members</small>
                    </div>
                </div>
            `;
        });
    }
    
    if (data.messages.length > 0) {
        html += '<h4>Messages</h4>';
        data.messages.forEach(msg => {
            html += `
                <div class="search-result-item">
                    <i class="fas fa-comment"></i>
                    <div>
                        <strong>${msg.sender_username}</strong>
                        <small>${msg.content.substring(0, 50)}...</small>
                    </div>
                </div>
            `;
        });
    }
    
    container.innerHTML = html;
}

// Helper function
function formatTimeAgo(timestamp) {
    const now = new Date();
    const time = new Date(timestamp);
    const diff = Math.floor((now - time) / 1000);
    
    if (diff < 60) return 'Just now';
    if (diff < 3600) return Math.floor(diff / 60) + 'm ago';
    if (diff < 86400) return Math.floor(diff / 3600) + 'h ago';
    return Math.floor(diff / 86400) + 'd ago';
}

// Initialize
console.log('✨ Advanced features loaded!');
console.log('📱 Status updates ready');
console.log('📊 Polls system ready');
console.log('❤️ Reactions ready');
console.log('🔍 Global search ready');