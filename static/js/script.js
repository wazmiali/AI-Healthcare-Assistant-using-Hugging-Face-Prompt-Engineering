/* ============================================================
   AI Healthcare Assistant — Advanced Frontend Script
   ============================================================ */

document.addEventListener("DOMContentLoaded", () => {
  // ===== DOM Elements =====
  const chatBox = document.getElementById("chatBox");
  const messageInput = document.getElementById("message");
  const sendBtn = document.getElementById("sendBtn");
  const newChatBtn = document.getElementById("newChat");
  const roleSelect = document.getElementById("role");
  const menuToggle = document.getElementById("menuToggle");
  const sidebar = document.getElementById("sidebar");
  const themeToggle = document.getElementById("themeToggle");
  const themeIcon = document.querySelector(".theme-icon");
  const currentThemeEl = document.getElementById("currentTheme");
  const chatHistoryList = document.getElementById("chatHistoryList");
  const fileInput = document.getElementById("fileInput");
  const fileInfo = document.getElementById("fileInfo");
  const fileNameEl = fileInfo ? fileInfo.querySelector(".file-name") : null;
  const fileRemoveBtn = document.getElementById("fileRemove");

  // ===== State =====
  let isStreaming = false;
  let currentController = null;
  let chatHistory = JSON.parse(localStorage.getItem("healthcareChatHistory")) || [];
  let currentRole = localStorage.getItem("healthcareUserRole") || "Patient";
  let currentTheme = localStorage.getItem("healthcareTheme") || "dark";
  let currentSessionId = localStorage.getItem("healthcareSessionId") || null;
  let uploadedFileContent = null;
  let uploadedFileName = null;

  // ===== Quick Suggestions =====
  const suggestions = [
    "What are the symptoms of diabetes?",
    "How can I lower my blood pressure?",
    "What should I do for a fever?",
    "Explain how vaccines work",
    "What are the warning signs of a heart attack?",
    "How much water should I drink daily?",
  ];

  // ===== Initialize =====
  init();

  function init() {
    renderChatHistory();
    renderSuggestions();
    restoreRole();
    restoreTheme();
    setupEventListeners();
    addWelcomeMessage();
    loadServerHistory();
  }

  // ===== Event Listeners =====
  function setupEventListeners() {
    sendBtn.addEventListener("click", handleSendMessage);
    messageInput.addEventListener("keypress", (e) => {
      if (e.key === "Enter" && !e.shiftKey) {
        e.preventDefault();
        handleSendMessage();
      }
    });

    newChatBtn.addEventListener("click", startNewChat);
    roleSelect.addEventListener("change", handleRoleChange);

    // Menu toggle for mobile
    if (menuToggle) {
      menuToggle.addEventListener("click", () => {
        sidebar.classList.toggle("active");
      });
    }

    // Theme toggle
    if (themeToggle) {
      themeToggle.addEventListener("click", toggleTheme);
    }

    // File upload
    if (fileInput) {
      fileInput.addEventListener("change", handleFileUpload);
    }

    // File remove
    if (fileRemoveBtn) {
      fileRemoveBtn.addEventListener("click", removeUploadedFile);
    }
  }

  // ===== Theme Management =====
  function restoreTheme() {
    applyTheme(currentTheme);
  }

  function applyTheme(theme) {
    document.body.setAttribute("data-theme", theme);
    currentTheme = theme;
    localStorage.setItem("healthcareTheme", theme);

    if (themeIcon) {
      themeIcon.textContent = theme === "dark" ? "☀️" : "🌙";
    }
    if (currentThemeEl) {
      currentThemeEl.textContent = theme === "dark" ? "Dark" : "Light";
    }
  }

  function toggleTheme() {
    const newTheme = currentTheme === "dark" ? "light" : "dark";
    applyTheme(newTheme);

    // Save to server
    fetch("/theme", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ theme: newTheme }),
    }).catch(() => {});
  }

  // ===== Role Management =====
  function restoreRole() {
    const roles = Array.from(roleSelect.options).map((o) => o.value);
    if (roles.includes(currentRole)) {
      roleSelect.value = currentRole;
    }
  }

  function handleRoleChange() {
    currentRole = roleSelect.value;
    localStorage.setItem("healthcareUserRole", currentRole);
  }

  // ===== New Chat =====
  function startNewChat() {
    if (isStreaming) {
      if (currentController) currentController.abort();
    }
    chatHistory = [];
    saveChatHistory();
    currentSessionId = null;
    localStorage.removeItem("healthcareSessionId");
    chatBox.innerHTML = "";
    addWelcomeMessage();
  }

  // ===== Welcome Message =====
  function addWelcomeMessage() {
    const welcomeText = `👋 Hello! I'm **MediAssist AI**, your AI Healthcare Assistant.

Ask me any healthcare-related question — I can help with symptoms, conditions, prevention, and general medical information. I can also answer general knowledge questions and analyze uploaded files.

**How can I assist you today?**`;
    addBotMessage(welcomeText, true);
  }

  // ===== Send Message =====
  async function handleSendMessage() {
    const text = messageInput.value.trim();
    if (!text || isStreaming) return;

    // Add user message
    addUserMessage(text);
    messageInput.value = "";
    messageInput.focus();

    // Save to history
    chatHistory.push({ role: "user", content: text });
    saveChatHistory();

    // Start streaming
    await streamBotResponse(text);
  }

  // ===== Send Suggestion =====
  function handleSuggestion(text) {
    if (isStreaming) return;
    messageInput.value = text;
    handleSendMessage();
  }

  // ===== User Message =====
  function addUserMessage(text) {
    const messageDiv = document.createElement("div");
    messageDiv.className = "message user";
    messageDiv.innerHTML = `
      <div class="message-avatar user-avatar">👤</div>
      <div class="message-content user-content">
        ${escapeHtml(text)}
      </div>
    `;
    chatBox.appendChild(messageDiv);
    scrollToBottom();
  }

  // ===== Bot Message (with streaming) =====
  async function streamBotResponse(question) {
    isStreaming = true;
    sendBtn.disabled = true;
    sendBtn.innerHTML = `<span>⏳</span> Thinking...`;

    // Create bot message container
    const botMessageDiv = document.createElement("div");
    botMessageDiv.className = "message bot";
    botMessageDiv.innerHTML = `
      <div class="message-avatar bot-avatar">🤖</div>
      <div class="message-content bot-content" id="botResponse">
        <div class="typing-indicator">
          <span class="typing-dot"></span>
          <span class="typing-dot"></span>
          <span class="typing-dot"></span>
        </div>
      </div>
    `;
    chatBox.appendChild(botMessageDiv);
    scrollToBottom();

    const responseEl = document.getElementById("botResponse");
    let fullResponse = "";

    try {
      // AbortController for cancellation
      currentController = new AbortController();

      const body = {
        message: question,
        role: currentRole,
      };

      // Include file content if uploaded
      if (uploadedFileContent) {
        body.file_content = uploadedFileContent;
      }

      const response = await fetch("/chat/stream", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(body),
        signal: currentController.signal,
      });

      if (!response.ok) {
        throw new Error(`Server error: ${response.status}`);
      }

      // Remove typing indicator, start streaming
      responseEl.innerHTML = "";

      const reader = response.body.getReader();
      const decoder = new TextDecoder();

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        const chunk = decoder.decode(value, { stream: true });
        fullResponse += chunk;
        responseEl.innerHTML = renderMarkdown(fullResponse);
        scrollToBottom();
      }

      // Save to history
      chatHistory.push({ role: "assistant", content: fullResponse });
      saveChatHistory();

      // Save to server
      saveServerHistory();

    } catch (error) {
      if (error.name === "AbortError") {
        responseEl.innerHTML = `<div class="error-content">⏹️ Response cancelled.</div>`;
      } else {
        console.error("Streaming error:", error);
        responseEl.innerHTML = `<div class="error-content">⚠️ Sorry, I encountered an error. Please try again.</div>`;
        fullResponse = "Sorry, I encountered an error. Please try again.";
      }
    } finally {
      isStreaming = false;
      currentController = null;
      sendBtn.disabled = false;
      sendBtn.innerHTML = `<span>📤</span> Send`;
    }
  }

  // ===== Bot Message (non-streaming) =====
  function addBotMessage(text, isWelcome = false) {
    const messageDiv = document.createElement("div");
    messageDiv.className = "message bot";
    messageDiv.innerHTML = `
      <div class="message-avatar bot-avatar">🤖</div>
      <div class="message-content bot-content">
        ${renderMarkdown(text)}
      </div>
    `;
    chatBox.appendChild(messageDiv);
    scrollToBottom();

    if (!isWelcome) {
      chatHistory.push({ role: "assistant", content: text });
      saveChatHistory();
    }
  }

  // ===== File Upload =====
  async function handleFileUpload(event) {
    const file = event.target.files[0];
    if (!file) return;

    // Show file info
    fileNameEl.textContent = file.name;
    fileInfo.style.display = "block";

    // Upload to server
    const formData = new FormData();
    formData.append("file", file);

    try {
      const response = await fetch("/upload", {
        method: "POST",
        body: formData,
      });

      const result = await response.json();

      if (result.success) {
        uploadedFileContent = result.content;
        uploadedFileName = result.filename;
        messageInput.placeholder = `File uploaded: ${file.name}. Ask a question about it...`;
      } else {
        alert(`Upload failed: ${result.error || "Unknown error"}`);
        removeUploadedFile();
      }
    } catch (error) {
      console.error("Upload error:", error);
      alert("Upload failed. Please try again.");
      removeUploadedFile();
    }
  }

  function removeUploadedFile() {
    uploadedFileContent = null;
    uploadedFileName = null;
    fileInfo.style.display = "none";
    fileNameEl.textContent = "";
    fileInput.value = "";
    messageInput.placeholder = "Ask your medical question... (e.g., What are the symptoms of diabetes?)";
  }

  // ===== Server Chat History =====
  async function loadServerHistory() {
    try {
      const response = await fetch("/history");
      const data = await response.json();

      const sessions = data.sessions || [];
      renderServerHistory(sessions);
    } catch (error) {
      console.error("Failed to load server history:", error);
    }
  }

  function renderServerHistory(sessions) {
    // Clear existing list
    chatHistoryList.innerHTML = "";

    if (sessions.length === 0) {
      chatHistoryList.innerHTML = `
        <div class="chat-history-empty">
          <p style="color: var(--text-secondary); font-size: 0.8rem; text-align: center; padding: 10px;">
            No saved chats yet.
          </p>
        </div>
      `;
      return;
    }

    sessions.forEach((session) => {
      const item = document.createElement("div");
      item.className = "chat-history-item";
      item.dataset.sessionId = session.id;

      const dateStr = new Date(session.updated_at).toLocaleDateString([], {
        month: "short",
        day: "numeric",
      });

      item.innerHTML = `
        <div class="chat-title" title="${escapeHtml(session.title)}">
          ${escapeHtml(session.title)}
          <div class="chat-meta">${dateStr} · ${session.message_count} messages</div>
        </div>
        <button class="chat-history-delete" title="Delete chat" onclick="deleteServerChat('${session.id}', event)">✕</button>
      `;

      item.addEventListener("click", (e) => {
        if (e.target.classList.contains("chat-history-delete")) return;
        loadServerChat(session.id);
      });

      chatHistoryList.appendChild(item);
    });
  }

  async function loadServerChat(sessionId) {
    try {
      const response = await fetch(`/history/${sessionId}`);
      const data = await response.json();

      if (data.messages) {
        // Switch to this chat
        chatHistory = data.messages;
        saveChatHistory();
        currentSessionId = sessionId;
        localStorage.setItem("healthcareSessionId", sessionId);

        // Render messages
        chatBox.innerHTML = "";
        data.messages.forEach((msg) => {
          if (msg.role === "user") {
            addUserMessage(msg.content);
          } else {
            addBotMessage(msg.content);
          }
        });
        scrollToBottom();
      }
    } catch (error) {
      console.error("Failed to load chat:", error);
    }
  }

  async function saveServerHistory() {
    if (!currentSessionId) {
      currentSessionId = generateSessionId();
      localStorage.setItem("healthcareSessionId", currentSessionId);
    }

    try {
      await fetch("/history/save", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          messages: chatHistory,
          session_id: currentSessionId,
        }),
      });

      // Refresh the history list
      loadServerHistory();
    } catch (error) {
      console.error("Failed to save server history:", error);
    }
  }

  async function deleteServerChat(sessionId, event) {
    event.stopPropagation();

    if (!confirm("Delete this chat?")) return;

    try {
      await fetch(`/history/delete/${sessionId}`, {
        method: "DELETE",
      });

      // If deleting current chat, start new chat
      if (sessionId === currentSessionId) {
        startNewChat();
      }

      loadServerHistory();
    } catch (error) {
      console.error("Failed to delete chat:", error);
    }
  }

  function generateSessionId() {
    return "chat_" + Date.now() + "_" + Math.random().toString(36).substr(2, 9);
  }

  // ===== Chat History (localStorage) =====
  function saveChatHistory() {
    localStorage.setItem("healthcareChatHistory", JSON.stringify(chatHistory));
  }

  function renderChatHistory() {
    if (chatHistory.length === 0) return;

    chatBox.innerHTML = "";
    chatHistory.forEach((msg) => {
      if (msg.role === "user") {
        addUserMessage(msg.content);
      } else {
        addBotMessage(msg.content);
      }
    });
    scrollToBottom();
  }

  // ===== Markdown Rendering =====
  function renderMarkdown(text) {
    if (typeof marked !== "undefined") {
      return marked.parse(text);
    }
    return escapeHtml(text).replace(/\n/g, "<br>");
  }

  // ===== Utility: Escape HTML =====
  function escapeHtml(text) {
    const div = document.createElement("div");
    div.textContent = text;
    return div.innerHTML;
  }

  // ===== Scroll =====
  function scrollToBottom() {
    chatBox.scrollTop = chatBox.scrollHeight;
  }

  // ===== Expose for debugging =====
  window.healthcareChat = {
    startNewChat,
    saveChatHistory,
    clearHistory: () => {
      chatHistory = [];
      saveChatHistory();
      chatBox.innerHTML = "";
      addWelcomeMessage();
    },
    loadServerHistory,
    deleteServerChat,
    toggleTheme,
  };
});
