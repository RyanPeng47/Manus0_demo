// Manus Chat - Interactive Script with Streaming Support

class ChatApp {
    constructor() {
        this.messagesContainer = document.getElementById('messagesContainer');
        this.messageInput = document.getElementById('messageInput');
        this.sendButton = document.getElementById('sendButton');
        this.apiUrl = 'http://localhost:8000/api/chat/stream';  // 流式API地址

        this.init();
    }

    init() {
        // Event listeners
        this.sendButton.addEventListener('click', () => this.sendMessage());
        this.messageInput.addEventListener('keydown', (e) => this.handleKeyDown(e));
        this.messageInput.addEventListener('input', () => this.autoResize());

        // Initialize
        this.messageInput.focus();
    }

    handleKeyDown(e) {
        // Send on Enter (without Shift)
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            this.sendMessage();
        }
    }

    async sendMessage() {
        const text = this.messageInput.value.trim();

        if (!text) return;

        // Disable send button to prevent multiple submissions
        this.sendButton.disabled = true;

        // Create and add user message
        this.addMessage(text, 'user');

        // Clear input
        this.messageInput.value = '';
        this.autoResize();

        // Scroll to bottom
        this.scrollToBottom();

        // Show thinking status with animated dots
        const thinkingMessage = this.addThinkingMessage();

        try {
            // 使用 EventSource 接收流式响应
            const url = `${this.apiUrl}`;
            const response = await fetch(url, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    message: text
                })
            });

            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            // 读取流式响应
            const reader = response.body.getReader();
            const decoder = new TextDecoder();
            let buffer = '';
            let taskListElement = null;
            let tasks = {};

            while (true) {
                const { done, value } = await reader.read();

                if (done) break;

                buffer += decoder.decode(value, { stream: true });
                const lines = buffer.split('\n');
                buffer = lines.pop() || '';

                for (const line of lines) {
                    if (line.startsWith('data: ')) {
                        const data = JSON.parse(line.slice(6));

                        switch (data.type) {
                            case 'status':
                                // 收到第一个状态更新，移除思考动画
                                if (thinkingMessage && thinkingMessage.parentNode) {
                                    thinkingMessage.remove();
                                }
                                // 显示实际状态
                                const statusMsg = this.addStatusMessage(data.message);
                                break;

                            case 'plan':
                                // 移除思考消息和状态消息，显示任务清单
                                if (thinkingMessage && thinkingMessage.parentNode) {
                                    thinkingMessage.remove();
                                }
                                taskListElement = this.addTaskList(data.analysis, data.tasks);
                                data.tasks.forEach(task => {
                                    tasks[task.id] = task;
                                });
                                break;

                            case 'task_start':
                                if (taskListElement) {
                                    this.updateTaskStatus(taskListElement, data.task_id, 'running');
                                }
                                break;

                            case 'task_complete':
                                if (taskListElement) {
                                    this.updateTaskStatus(taskListElement, data.task_id, 'completed');
                                }
                                break;

                            case 'complete':
                                // 移除任务清单
                                if (taskListElement) {
                                    taskListElement.remove();
                                }
                                // 显示 AI 回复
                                this.addMessage(data.message, 'system');
                                this.scrollToBottom();
                                break;

                            case 'error':
                                // 移除任务清单
                                if (taskListElement) {
                                    taskListElement.remove();
                                }
                                this.addMessage(`错误：${data.message}`, 'system');
                                break;
                        }
                    }
                }
            }

        } catch (error) {
            console.error('发送消息失败:', error);
            if (thinkingMessage && thinkingMessage.parentNode) {
                thinkingMessage.remove();
            }
            this.addMessage('抱歉，发送消息失败。请确保后端服务正在运行。', 'system');
            this.scrollToBottom();
        } finally {
            // Re-enable send button
            this.sendButton.disabled = false;
            // Focus back on input
            this.messageInput.focus();
        }
    }

    addStatusMessage(message) {
        const messageGroup = document.createElement('div');
        messageGroup.className = 'message-group system-group';

        const messageDiv = document.createElement('div');
        messageDiv.className = 'message system-message status-message';

        const messageContent = document.createElement('div');
        messageContent.className = 'message-content';
        messageContent.innerHTML = `
            <div class="status-indicator">
                <div class="spinner"></div>
                <span>${message}</span>
            </div>
        `;

        messageDiv.appendChild(messageContent);
        messageGroup.appendChild(messageDiv);
        this.messagesContainer.appendChild(messageGroup);

        this.scrollToBottom();
        return messageGroup;
    }

    updateStatusMessage(statusElement, message) {
        if (statusElement && statusElement.parentNode) {
            const span = statusElement.querySelector('.status-indicator span');
            if (span) {
                span.textContent = message;
            }
        }
    }

    addThinkingMessage() {
        const messageGroup = document.createElement('div');
        messageGroup.className = 'message-group system-group';

        const messageDiv = document.createElement('div');
        messageDiv.className = 'message system-message thinking-message';

        const messageContent = document.createElement('div');
        messageContent.className = 'message-content';
        messageContent.innerHTML = `
            <div class="thinking-indicator">
                <span class="thinking-text">思考中</span>
                <span class="thinking-dot" style="animation-delay: 0s">.</span>
                <span class="thinking-dot" style="animation-delay: 0.2s">.</span>
                <span class="thinking-dot" style="animation-delay: 0.4s">.</span>
            </div>
        `;

        messageDiv.appendChild(messageContent);
        messageGroup.appendChild(messageDiv);
        this.messagesContainer.appendChild(messageGroup);

        this.scrollToBottom();
        return messageGroup;
    }

    addTaskList(analysis, tasks) {
        const messageGroup = document.createElement('div');
        messageGroup.className = 'message-group system-group';

        const messageDiv = document.createElement('div');
        messageDiv.className = 'message system-message task-list-message';

        const messageContent = document.createElement('div');
        messageContent.className = 'message-content';

        let html = `
            <div class="task-list">
                <div class="task-list-header">
                    <span class="task-list-icon">📋</span>
                    <span class="task-list-title">任务规划</span>
                </div>
                <div class="task-analysis">${analysis}</div>
                <div class="tasks">
        `;

        tasks.forEach(task => {
            html += `
                <div class="task-item" data-task-id="${task.id}">
                    <div class="task-checkbox">
                        <span class="checkbox-icon">⭕</span>
                    </div>
                    <div class="task-desc">${task.description}</div>
                    ${task.needsTool ? '<span class="task-tool-badge">🔧</span>' : ''}
                </div>
            `;
        });

        html += `
                </div>
            </div>
        `;

        messageContent.innerHTML = html;
        messageDiv.appendChild(messageContent);
        messageGroup.appendChild(messageDiv);
        this.messagesContainer.appendChild(messageGroup);

        this.scrollToBottom();
        return messageGroup;
    }

    updateTaskStatus(taskListElement, taskId, status) {
        const taskItem = taskListElement.querySelector(`[data-task-id="${taskId}"]`);
        if (taskItem) {
            const checkbox = taskItem.querySelector('.checkbox-icon');
            if (status === 'running') {
                checkbox.textContent = '⏳';
                checkbox.className = 'checkbox-icon running';
            } else if (status === 'completed') {
                checkbox.textContent = '✅';
                checkbox.className = 'checkbox-icon completed';
                taskItem.classList.add('completed');
            }
        }
    }

    addMessage(text, type = 'user') {
        const messageGroup = document.createElement('div');
        messageGroup.className = `message-group ${type}-group`;

        const message = document.createElement('div');
        message.className = `message ${type}-message`;

        const messageContent = document.createElement('div');
        messageContent.className = 'message-content';

        // Support for line breaks
        const formattedText = text.replace(/\n/g, '<br>');
        messageContent.innerHTML = formattedText;

        const timestamp = document.createElement('div');
        timestamp.className = 'message-timestamp';
        timestamp.textContent = this.getCurrentTime();

        message.appendChild(messageContent);
        message.appendChild(timestamp);
        messageGroup.appendChild(message);

        this.messagesContainer.appendChild(messageGroup);

        // Trigger animation
        setTimeout(() => {
            messageGroup.style.animation = 'fadeInUp 0.4s cubic-bezier(0.16, 1, 0.3, 1)';
        }, 10);
    }

    getCurrentTime() {
        const now = new Date();
        const hours = now.getHours().toString().padStart(2, '0');
        const minutes = now.getMinutes().toString().padStart(2, '0');
        return `${hours}:${minutes}`;
    }

    autoResize() {
        this.messageInput.style.height = 'auto';
        this.messageInput.style.height = this.messageInput.scrollHeight + 'px';
    }

    scrollToBottom() {
        setTimeout(() => {
            this.messagesContainer.scrollTo({
                top: this.messagesContainer.scrollHeight,
                behavior: 'smooth'
            });
        }, 100);
    }
}

// Initialize app when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    new ChatApp();
});

// Add some visual polish with cursor effects
document.addEventListener('mousemove', (e) => {
    const sendButton = document.getElementById('sendButton');
    if (!sendButton) return;

    const rect = sendButton.getBoundingClientRect();
    const x = e.clientX - rect.left;
    const y = e.clientY - rect.top;

    const centerX = rect.width / 2;
    const centerY = rect.height / 2;

    const deltaX = (x - centerX) / centerX;
    const deltaY = (y - centerY) / centerY;

    if (sendButton.matches(':hover')) {
        sendButton.style.transform = `translateY(-2px) rotateX(${deltaY * -5}deg) rotateY(${deltaX * 5}deg)`;
    }
});

// Reset button transform when not hovering
document.getElementById('sendButton')?.addEventListener('mouseleave', function() {
    this.style.transform = '';
});
