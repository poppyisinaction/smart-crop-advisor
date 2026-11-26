/**
 * Smart Crop Advisor AI - Frontend JavaScript Engine
 */

document.addEventListener('DOMContentLoaded', () => {
  initThemeToggle();
  initFloatingChatbot();
  initImageUploadPreview();
  initToastAlerts();
});

/**
 * 1. Dark Mode & Theme Toggle
 */
function initThemeToggle() {
  const themeToggleBtn = document.getElementById('themeToggleBtn');
  const themeIcon = document.getElementById('themeIcon');
  const savedTheme = localStorage.getItem('smartcrop_theme') || 'light';

  document.documentElement.setAttribute('data-theme', savedTheme);
  updateThemeIcon(savedTheme);

  if (themeToggleBtn) {
    themeToggleBtn.addEventListener('click', () => {
      const currentTheme = document.documentElement.getAttribute('data-theme');
      const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
      document.documentElement.setAttribute('data-theme', newTheme);
      localStorage.setItem('smartcrop_theme', newTheme);
      updateThemeIcon(newTheme);
    });
  }

  function updateThemeIcon(theme) {
    if (!themeIcon) return;
    if (theme === 'dark') {
      themeIcon.classList.remove('fa-moon');
      themeIcon.classList.add('fa-sun');
    } else {
      themeIcon.classList.remove('fa-sun');
      themeIcon.classList.add('fa-moon');
    }
  }
}

/**
 * Helper to get CSRF token from cookies
 */
function getCookie(name) {
  let cookieValue = null;
  if (document.cookie && document.cookie !== '') {
    const cookies = document.cookie.split(';');
    for (let i = 0; i < cookies.length; i++) {
      const cookie = cookies[i].trim();
      if (cookie.substring(0, name.length + 1) === (name + '=')) {
        cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
        break;
      }
    }
  }
  return cookieValue;
}

/**
 * 2. Floating AI Agricultural Chatbot Client
 */
function initFloatingChatbot() {
  const chatToggleBtn = document.getElementById('floatingChatbotToggle');
  const chatWindow = document.getElementById('floatingChatbotWindow');
  const chatCloseBtn = document.getElementById('chatWindowClose');
  const chatInput = document.getElementById('floatingChatInput');
  const chatSendBtn = document.getElementById('floatingChatSend');
  const chatMessagesContainer = document.getElementById('floatingChatMessages');
  const chatClearBtn = document.getElementById('floatingChatClear');
  const typingIndicator = document.getElementById('floatingChatTyping');

  if (!chatToggleBtn || !chatWindow) return;

  chatToggleBtn.addEventListener('click', () => {
    chatWindow.classList.toggle('hidden');
    if (!chatWindow.classList.contains('hidden')) {
      scrollToBottom();
      if (chatInput) chatInput.focus();
    }
  });

  if (chatCloseBtn) {
    chatCloseBtn.addEventListener('click', () => {
      chatWindow.classList.add('hidden');
    });
  }

  // Send message on click
  if (chatSendBtn && chatInput) {
    chatSendBtn.addEventListener('click', handleSendMessage);
    chatInput.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        handleSendMessage();
      }
    });
  }

  // Clear chat
  if (chatClearBtn) {
    chatClearBtn.addEventListener('click', async () => {
      if (!confirm('Clear this chat conversation?')) return;
      try {
        const csrftoken = getCookie('csrftoken');
        const res = await fetch('/chatbot/api/clear/', {
          method: 'POST',
          headers: {
            'X-CSRFToken': csrftoken,
            'Content-Type': 'application/json'
          }
        });
        if (res.ok) {
          if (chatMessagesContainer) {
            chatMessagesContainer.innerHTML = `
              <div class="chat-bubble ai">
                👋 Hello! I am your <strong>Smart Crop Advisor AI</strong>. How can I assist you with your crops, soil, pest diagnostics, or seasonal farming today?
              </div>
            `;
          }
        }
      } catch (err) {
        console.error('Error clearing chat:', err);
      }
    });
  }

  async function handleSendMessage() {
    const text = chatInput.value.trim();
    if (!text) return;

    // Append user bubble
    appendBubble('user', text);
    chatInput.value = '';
    scrollToBottom();

    // Show typing
    if (typingIndicator) typingIndicator.classList.remove('d-none');
    scrollToBottom();

    try {
      const csrftoken = getCookie('csrftoken');
      const response = await fetch('/chatbot/api/send/', {
        method: 'POST',
        headers: {
          'X-CSRFToken': csrftoken,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ message: text })
      });

      const data = await response.json();
      if (typingIndicator) typingIndicator.classList.add('d-none');

      if (data.status === 'success') {
        appendBubble('ai', data.reply);
      } else {
        appendBubble('ai', "I encountered an issue processing your query. Please try again or ask about soil, crop choices, or pest control.");
      }
    } catch (error) {
      if (typingIndicator) typingIndicator.classList.add('d-none');
      appendBubble('ai', "Network error connecting to agricultural intelligence engine. Please check your internet connection.");
    }

    scrollToBottom();
  }

  function appendBubble(sender, content) {
    if (!chatMessagesContainer) return;
    const bubble = document.createElement('div');
    bubble.className = `chat-bubble ${sender}`;

    // Simple markdown-ish conversion for line breaks and bold
    let formatted = content
      .replace(/\n\n/g, '<br><br>')
      .replace(/\n/g, '<br>')
      .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
      .replace(/\*(.*?)\*/g, '<em>$1</em>');

    bubble.innerHTML = formatted;
    chatMessagesContainer.appendChild(bubble);
  }

  function scrollToBottom() {
    if (chatMessagesContainer) {
      chatMessagesContainer.scrollTop = chatMessagesContainer.scrollHeight;
    }
  }
}

/**
 * 3. Leaf Disease Image Upload & Drag-and-Drop Preview
 */
function initImageUploadPreview() {
  const dropzone = document.getElementById('leafDropzone');
  const fileInput = document.getElementById('leafImageInput');
  const previewContainer = document.getElementById('previewContainer');
  const previewImage = document.getElementById('previewImage');
  const dropzonePrompt = document.getElementById('dropzonePrompt');

  if (!fileInput) return;

  fileInput.addEventListener('change', handleFileSelect);

  if (dropzone) {
    dropzone.addEventListener('click', () => fileInput.click());

    ['dragenter', 'dragover'].forEach(eventName => {
      dropzone.addEventListener(eventName, (e) => {
        e.preventDefault();
        e.stopPropagation();
        dropzone.classList.add('dragover');
      }, false);
    });

    ['dragleave', 'drop'].forEach(eventName => {
      dropzone.addEventListener(eventName, (e) => {
        e.preventDefault();
        e.stopPropagation();
        dropzone.classList.remove('dragover');
      }, false);
    });

    dropzone.addEventListener('drop', (e) => {
      const dt = e.dataTransfer;
      const files = dt.files;
      if (files.length > 0) {
        fileInput.files = files;
        handleFileSelect();
      }
    });
  }

  function handleFileSelect() {
    const file = fileInput.files[0];
    if (file) {
      if (file.size > 5 * 1024 * 1024) {
        alert('File size exceeds 5MB limit. Please choose a smaller photo.');
        fileInput.value = '';
        return;
      }
      const reader = new FileReader();
      reader.onload = (e) => {
        if (previewImage) previewImage.src = e.target.result;
        if (previewContainer) previewContainer.style.display = 'block';
        if (dropzonePrompt) dropzonePrompt.style.display = 'none';
      };
      reader.readAsDataURL(file);
    }
  }
}

/**
 * 4. Auto-dismiss alerts
 */
function initToastAlerts() {
  const alerts = document.querySelectorAll('.alert-dismissible');
  alerts.forEach(alert => {
    setTimeout(() => {
      try {
        const bsAlert = new bootstrap.Alert(alert);
        bsAlert.close();
      } catch (e) {}
    }, 6000);
  });
}
