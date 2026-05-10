<template>
  <div class="chat-container">
    <div class="chat-header">
      <div class="session-controls">
        <button @click="createNewSession" class="new-session-btn">+ 新会话</button>
        <button @click="clearHistory" class="clear-btn">清空当前</button>
        <div class="model-selector">
          <select v-model="selectedModel">
            <option value="zhipuai">智谱AI</option>
            <option value="openai">GPT系列</option>
            <option value="deepseek">DeepSeek</option>
          </select>
        </div>
        <button @click="toggleHistory" class="history-btn">{{ showHistory ? '隐藏历史' : '显示历史' }}</button>
      </div>
    </div>

    <!-- 非阻塞通知 -->
    <div v-if="notification.visible" :class="['chat-notice', notification.type]">
      {{ notification.message }}
    </div>
    
    <!-- 对话历史区域（纵向布局） -->
    <div v-if="showHistory" :class="['history-sidebar', { 'history-full': showHistory }]">
      <h3>对话历史</h3>
      <div class="history-filters">
        <button 
          :class="['filter-btn', { active: activeFilter === 'all' }]" 
          @click="filterConversations('all')"
        >
          全部
        </button>
        <button 
          :class="['filter-btn', { active: activeFilter === 'rated' }]" 
          @click="filterConversations('rated')"
        >
          已评分
        </button>
        <button 
          :class="['filter-btn', { active: activeFilter === 'feedback' }]" 
          @click="filterConversations('feedback')"
        >
          有反馈
        </button>
      </div>
      <div class="history-list">
        <div 
          v-for="conv in filteredConversations" 
          :key="conv.id" 
          class="history-item"
        >
          <div class="history-content" @click="loadConversation(conv)">
            <div class="history-question">{{ conv.question }}</div>
            <div class="history-date">{{ formatDate(conv.created_at) }}</div>
            <div class="history-rating" v-if="conv.rating">
              <span v-for="n in 5" :key="n" :class="{ 'rated': n <= conv.rating }">★</span>
              ({{ conv.rating }})
            </div>
          </div>
          <div class="delete-area">
            <div v-if="deleteConfirmId === conv.id" class="delete-confirm">
              <span>确定要删除吗？</span>
              <button @click="confirmDeleteConversation(conv.id)" class="confirm-btn">确认</button>
              <button @click="cancelDelete" class="cancel-btn">取消</button>
            </div>
            <button v-else @click="requestDeleteConversation(conv.id)" class="delete-history-btn" title="删除对话">❌</button>
          </div>
        </div>
      </div>
    </div>

    <div v-if="!showHistory" class="chat-messages" ref="messagesContainer">
      <!-- NOTE: messages container is scrollable; header is sticky -->      <div 
        v-for="message in messages" 
        :key="message.id" 
        :class="['message', message.role]"
      >
        <div class="message-content">
          <div class="message-avatar">
            <span v-if="message.role === 'user'" class="avatar-user">我</span>
            <span v-else class="avatar-bot">AI</span>
          </div>
          <div class="message-text">
            <div v-if="message.role === 'assistant' && message.isStreaming" class="typing-indicator">
              <span></span>
              <span></span>
              <span></span>
            </div>
            <div v-else class="message-text-content" v-html="formatMessage(message.content)"></div>
            <div v-if="message.sourceDocuments && message.role === 'assistant'" class="source-documents">
              <details>
                <summary>📎 参考资料 ({{ message.sourceDocuments.length }})</summary>
                <ul>
                  <li v-for="(doc, index) in message.sourceDocuments" :key="index" class="source-item">
                    <div class="source-content">{{ formatSourceDoc(doc) }}</div>
                    <div class="source-meta" v-if="doc.metadata && doc.metadata.filename">📄 {{ doc.metadata.filename }}</div>
                  </li>
                </ul>
              </details>
            </div>
            <div v-if="message.conversationId && message.role === 'assistant'" class="feedback-section">
              <div class="rating-section">
                <span>评分:</span>
                <div class="rating-stars">
                  <span 
                    v-for="n in 5" 
                    :key="n"
                    @click="submitRating(message.conversationId, n)"
                    :class="['star', { 'rated': n <= (message.rating || 0) }]"
                  >
                    ★
                  </span>
                </div>
              </div>
              <div class="feedback-input">
                <textarea 
                  v-model="message.feedbackText" 
                  placeholder="请输入反馈意见..."
                  rows="2"
                ></textarea>
                <button 
                  @click="submitFeedback(message.conversationId, message.feedbackText)" 
                  class="feedback-submit-btn"
                  :disabled="!message.feedbackText"
                >
                  提交反馈
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <div class="chat-input-area">
      <div class="search-bar" v-if="showHistory">
        <input
          type="text"
          v-model="searchQuery"
          placeholder="搜索对话历史..."
          @input="searchConversations"
        />
        <button @click="searchConversations" class="search-btn">搜索</button>
        <button @click="showHistory = false" class="close-btn">关闭</button>
      </div>
      
      <div class="input-container">
        <textarea
          v-model="inputMessage"
          placeholder="请输入您的问题..."
          @keydown.enter="handleEnterKey"
          :disabled="isAsking"
          ref="inputTextarea"
        ></textarea>
        <button 
          @click="sendMessage" 
          :disabled="isAsking || !inputMessage.trim()"
          class="send-button"
        >
          {{ isAsking ? '发送中...' : '发送' }}
        </button>
      </div>
    </div>
    

  </div>
</template>

<script>
import { api } from '@/api';

export default {
  name: 'ChatView',
  data() {
    return {
      messages: [
        {
          id: 1,
          role: 'assistant',
          content: '您好！我是企业AI知识库助手，可以回答您关于企业知识库的问题。请随时提问。',
          isStreaming: false
        }
      ],
      inputMessage: '',
      isAsking: false,
      selectedModel: 'openai', // 默认使用本地模型(无需API密钥)
      nextId: 2,
      showHistory: false,
      conversationHistory: [],
      filteredConversations: [],
      activeFilter: 'all',
      searchQuery: '',
      user: { id: 1, username: 'user' },
      notification: { visible: false, message: '', type: 'success' },
      deleteConfirmId: null
    };
  },
  mounted() {
    this.$nextTick(() => {
      this.scrollToBottom();
    });
    
    // 添加环境变量检查
    if (typeof process !== 'undefined' && process.env) {
      console.log('VUE_APP_API_BASE_URL:', process.env.VUE_APP_API_BASE_URL);
    }
    
    // 确保API对象存在（使用导入的 api）
    if (api && api.getConversations) {
      this.loadConversationHistory();
    } else {
      console.warn('API对象未初始化');
    }
  },
  activated() {
    // 组件被激活时，重新加载对话历史（可选）
    if (api && api.getConversations) {
      this.loadConversationHistory();
    }
    this.$nextTick(() => {
      this.scrollToBottom();
    });
  },
  updated() {
    this.$nextTick(() => {
      this.scrollToBottom();
    });
  },
  methods: {
    async loadConversationHistory() {
      try {
        // 检查API对象是否存在
        if (!api || !api.getConversations) {
          console.error('API方法getConversations不存在或未正确初始化');
          return;
        }
        
        // 传递用户ID参数
        const response = await api.getConversations();
        if (response.data.status === 'success') {
          this.conversationHistory = response.data.conversations;
          this.filteredConversations = [...this.conversationHistory];
        }
      } catch (error) {
        console.error('加载对话历史失败:', error);
      }
    },
    async sendMessage() {
      const question = this.inputMessage.trim();
      if (!question || this.isAsking) return;

      // 添加用户消息到对话
      const userMessage = {
        id: this.nextId++,
        role: 'user',
        content: question,
        isStreaming: false
      };
      this.messages.push(userMessage);
      this.inputMessage = '';

      // 添加AI消息占位符
      const aiMessage = {
        id: this.nextId++,
        role: 'assistant',
        content: '',
        isStreaming: true,
        sourceDocuments: [],
        conversationId: null,
        rating: null,
        feedbackText: ''
      };
      this.messages.push(aiMessage);

      this.isAsking = true;

      try {
        // 调用后端API
        const response = await api.askQuestion({
          question: question,
          model_type: this.selectedModel
        });

        const data = response.data || {};

        if (data.status === 'success') {
          // 更新AI消息内容
          const aiMsgIndex = this.messages.findIndex(msg => msg.id === aiMessage.id);
          if (aiMsgIndex !== -1) {
            this.messages.splice(aiMsgIndex, 1, {
              ...aiMessage,
              content: data.answer || data.answer_text || '（无回答）',
              sourceDocuments: data.source_documents || data.sourceDocuments || [],
              conversationId: data.conversation_id || null,
              isStreaming: false
            });
          }

          // 重新加载对话历史以包含最新对话
          this.loadConversationHistory();
        } else {
          // 错误处理
          const aiMsgIndex = this.messages.findIndex(msg => msg.id === aiMessage.id);
          if (aiMsgIndex !== -1) {
            this.messages.splice(aiMsgIndex, 1, {
              ...aiMessage,
              content: data.message || '抱歉，回答生成失败，请稍后重试。',
              isStreaming: false
            });
          }
        }
      } catch (error) {
        console.error('发送消息失败:', error);
        // 检查错误详情
        const aiMsgIndex = this.messages.findIndex(msg => msg.id === aiMessage.id);
        if (aiMsgIndex !== -1) {
          let errorMsg = '网络错误：无法连接到服务器或请求超时，请检查网络连接后重试。';

          // 区分超时
          if (error.code === 'ECONNABORTED' || (error.message && error.message.toLowerCase().includes('timeout'))) {
            console.error('请求超时:', error.message);
            errorMsg = '请求超时：生成回答可能需要更长时间，请稍后重试。';
          } else if (error.response) {
            console.error('API响应错误:', error.response.status, error.response.data);
            errorMsg = `API响应错误: ${error.response.status} - ${error.response.data.message || '请求失败'}`;
          } else if (error.request) {
            console.error('网络请求错误:', error.request);
            errorMsg = '网络错误：无法连接到服务器或请求被中断，请检查网络连接后重试。';
          } else {
            console.error('请求设置错误:', error.message);
            errorMsg = `请求错误: ${error.message}`;
          }

          // 同时以非阻塞通知显示错误，便于用户立即察觉
          this.showNotification(errorMsg, (error.code === 'ECONNABORTED' || (error.message && error.message.toLowerCase().includes('timeout'))) ? 'warning' : 'error');

          this.messages.splice(aiMsgIndex, 1, {
            ...aiMessage,
            content: errorMsg,
            isStreaming: false
          });
        }
      } finally {
        // 确保滚动到最新消息
        this.isAsking = false;
        this.$nextTick(() => this.scrollToBottom());
      }
    },
    
    handleEnterKey(event) {
      if (event.shiftKey) {
        // 如果按下了Shift+Enter，则换行
        return;
      }
      event.preventDefault(); // 阻止默认换行行为
      this.sendMessage();
    },
    
    scrollToBottom() {
      if (this.$refs.messagesContainer) {
        this.$refs.messagesContainer.scrollTop = this.$refs.messagesContainer.scrollHeight;
      }
    },
    
    formatMessage(content) {
      return content.replace(/\n/g, '<br>');
    },

    formatSourceDoc(doc) {
      if (typeof doc === 'string') {
        try {
          const parsed = JSON.parse(doc);
          return parsed.content || doc;
        } catch {
          return doc;
        }
      }
      return doc.content || JSON.stringify(doc);
    },

    parseSourceDocuments(sourceStr) {
      if (!sourceStr) return [];
      try {
        const parsed = JSON.parse(sourceStr);
        if (Array.isArray(parsed)) return parsed;
        if (typeof parsed === 'object') return [parsed];
        return [sourceStr];
      } catch {
        const cleaned = sourceStr.replace(/^\[|\]$/g, '').trim();
        if (!cleaned) return [];
        const items = cleaned.split('},').map(s => s.trim().replace(/^[{]$/, '')).filter(Boolean);
        return items.map(item => {
          try { return JSON.parse(item); } catch { return { content: item }; }
        });
      }
    },
    
    async loadConversation(conversation) {
      // 清空当前对话（保留欢迎消息）
      this.messages = [
        {
          id: 1,
          role: 'assistant',
          content: '您正在查看历史对话，以下是之前的问答记录：',
          isStreaming: false
        },
        {
          id: this.nextId++,
          role: 'user',
          content: conversation.question,
          isStreaming: false
        },
        {
          id: this.nextId++,
          role: 'assistant',
          content: conversation.answer,
          isStreaming: false,
          sourceDocuments: this.parseSourceDocuments(conversation.source_document),
          conversationId: conversation.id,
          rating: conversation.rating || null,
          feedbackText: conversation.feedback_text || ''
        }
      ];
      
      // 关闭历史侧边栏
      this.showHistory = false;
    },
    
    clearHistory() {
      // 重置对话状态
      this.messages = [
        {
          id: 1,
          role: 'assistant',
          content: '对话历史已清空，您可以开始新的提问。',
          isStreaming: false
        }
      ];
      this.nextId = 2;
    },
    
    toggleHistory() {
      this.showHistory = !this.showHistory;
      if (this.showHistory) {
        // 确保历史记录是最新的
        this.loadConversationHistory();
        this.filteredConversations = [...this.conversationHistory];
      }
    },
    
    formatDate(dateString) {
      if (!dateString) return '';
      const date = new Date(dateString);
      return date.toLocaleString('zh-CN');
    },
    
    async submitRating(conversationId, rating) {
      try {
        // 调用后端API提交评分
        const response = await api.submitRating(conversationId, rating);
        
        // 更新本地消息状态
        const message = this.messages.find(msg => msg.conversationId === conversationId);
        if (message) {
          message.rating = rating;
        }
        
        // 更新历史记录中的评分
        const historyItem = this.conversationHistory.find(c => c.id === conversationId);
        if (historyItem) {
          historyItem.rating = rating;
        }
        
        // 更新过滤后的列表
        this.filteredConversations = [...this.conversationHistory];
        
        this.showNotification(`评分已更新为 ${rating} 星`, 'success');
      } catch (error) {
        console.error('提交评分失败:', error);
        this.showNotification('提交评分失败，请稍后重试。', 'error');
      }
    },  // 添加缺失的逗号
    
    async submitFeedback(conversationId, feedbackText) {
      if (!feedbackText || !feedbackText.trim()) {
        this.showNotification('请输入反馈内容', 'warning');
        return;
      }
      try {
        await api.submitTextFeedback(conversationId, feedbackText);
        // 更新本地消息状态
        const message = this.messages.find(msg => msg.conversationId === conversationId);
        if (message) {
          message.feedbackText = '';
        }
        const historyItem = this.conversationHistory.find(c => c.id === conversationId);
        if (historyItem) {
          historyItem.feedback_text = feedbackText;
        }
        this.filteredConversations = [...this.conversationHistory];
        this.showNotification('反馈已提交，感谢您的意见！', 'success');
      } catch (error) {
        console.error('提交反馈失败:', error);
        this.showNotification('提交反馈失败，请稍后重试。', 'error');
      }
    },

    requestDeleteConversation(conversationId) {
      this.deleteConfirmId = conversationId;
    },

    async confirmDeleteConversation(conversationId) {
      try {
        await api.deleteConversation(conversationId);
        // 从本地列表中移除
        this.conversationHistory = this.conversationHistory.filter(c => c.id !== conversationId);
        this.filteredConversations = [...this.conversationHistory];
        if (this.deleteConfirmId === conversationId) this.deleteConfirmId = null;
        this.showNotification('对话记录已删除', 'success');
      } catch (error) {
        console.error('删除对话失败:', error);
        this.showNotification('删除对话失败，请稍后重试。', 'error');
        this.deleteConfirmId = null;
      }
    },

    cancelDelete() {
      this.deleteConfirmId = null;
    },



    createNewSession() {
      // 重置对话状态
      this.messages = [
        {
          id: 1,
          role: 'assistant',
          content: '新会话已创建，您可以开始新的提问。',
          isStreaming: false
        }
      ];
      this.nextId = 2;
    },
    
    async deleteConversation(conversationId) {
      try {
        await api.deleteConversation(conversationId);
        // 从本地列表中移除
        this.conversationHistory = this.conversationHistory.filter(c => c.id !== conversationId);
        this.filteredConversations = [...this.conversationHistory];
        this.showNotification('对话记录已删除', 'success');
      } catch (error) {
        console.error('删除对话失败:', error);
        this.showNotification('删除对话失败，请稍后重试。', 'error');
      }
    },

    
    filterConversations(filterType) {
      this.activeFilter = filterType;
      
      switch (filterType) {
        case 'rated':
          this.filteredConversations = this.conversationHistory.filter(c => c.rating && c.rating > 0);
          break;
        case 'feedback':
          this.filteredConversations = this.conversationHistory.filter(c => c.feedback_text && c.feedback_text.trim() !== '');
          break;
        case 'all':
        default:
          this.filteredConversations = [...this.conversationHistory];
          break;
      }
    },
    
    searchConversations() {
      if (!this.searchQuery.trim()) {
        this.filterConversations(this.activeFilter);
        return;
      }
      
      const query = this.searchQuery.toLowerCase();
      this.filteredConversations = this.conversationHistory.filter(c => 
        c.question.toLowerCase().includes(query) || 
        (c.answer && c.answer.toLowerCase().includes(query))
      );
    },
    
    getUserId() {
      return 1;
    },

    showNotification(message, type = 'success', duration = 3000) {
      this.notification.visible = true;
      this.notification.message = message;
      this.notification.type = type;
      // 自动隐藏
      setTimeout(() => {
        this.notification.visible = false;
      }, duration);
    }
  }
};
</script>

<style scoped>
/* 引用全局定义的三种主题颜色 */
.chat-container {
  --chat-header-height: 72px; /* 高度可根据需要微调 */
  display: flex;
  flex-direction: column;
  height: 100vh; /* 使用全高 */
  position: relative;
  overflow: hidden;
  padding-top: 0; /* header 用 margin 控制间距 */
}
  
.chat-header {
  position: fixed; /* 固定在视口 */
  top: 64px; /* 在全局头部下面 */
  left: 0;
  right: 0;
  height: var(--chat-header-height);
  padding: 12px 20px;
  background: white;
  border-bottom: 1px solid rgba(0, 0, 0, 0.1);
  z-index: 40;
  display: flex;
  align-items: center;
}

.chat-messages {
  flex: 1;
  margin-top: var(--chat-header-height); /* 确保内容紧贴固定 header */
  padding: 20px 20px 150px; /* 下边距保证不被输入框覆盖 */
  overflow-y: auto;
  background-color: white;
}
 
.session-controls {
  display: flex;
  gap: 10px;
}

.new-session-btn, .clear-btn {
  padding: 6px 12px;
  background: var(--primary-color);
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 14px;
}

.clear-btn {
  background: var(--primary-color);
}

.message {
  margin-bottom: 20px;
  display: flex;
}

.message.user {
  justify-content: flex-end;
}

.message-content {
  display: flex;
  max-width: 80%;
  gap: 10px;
}

.message.user .message-content {
  flex-direction: row-reverse;
}

.message-avatar {
  font-size: 24px;
  min-width: 36px;
  display: flex;
  align-items: flex-start;
}

.avatar-user {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: var(--secondary-color);
  color: white;
  font-size: 13px;
  font-weight: 600;
  line-height: 32px;
  text-align: center;
  flex-shrink: 0;
}

.avatar-bot {
  width: 32px;
  height: 32px;
  border-radius: 8px;
  background: var(--primary-color);
  color: white;
  font-size: 11px;
  font-weight: 700;
  letter-spacing: -0.5px;
  line-height: 32px;
  text-align: center;
  flex-shrink: 0;
}

.message-text {
  flex: 1;
}

.message-text-content {
  padding: 12px 16px;
  border-radius: 18px;
  line-height: 1.5;
}

.message.user .message-text-content {
  background-color: var(--primary-color);
  color: white;
}

.message.assistant .message-text-content {
  background-color: rgba(49, 130, 206, 0.1);
  color: var(--secondary-color);
}

.source-documents {
  margin-top: 8px;
  padding: 10px 14px;
  background-color: rgba(49, 130, 206, 0.06);
  border-radius: 8px;
  font-size: 13px;
  border-left: 3px solid var(--primary-color);
}

.source-documents summary {
  cursor: pointer;
  color: var(--secondary-color);
  font-weight: 600;
  padding: 2px 0;
}

.source-documents ul {
  margin: 6px 0 0 0;
  padding-left: 0;
  list-style: none;
}

.source-documents li {
  margin: 6px 0;
}

.source-item {
  background: white;
  padding: 8px 12px;
  border-radius: 6px;
  border: 1px solid #e5e7eb;
}

.source-content {
  color: #374151;
  line-height: 1.5;
  word-break: break-word;
}

.source-meta {
  margin-top: 4px;
  font-size: 11px;
  color: #9ca3af;
}

.feedback-section {
  margin-top: 12px;
  padding: 10px;
  background-color: rgba(49, 130, 206, 0.05);
  border-radius: 4px;
}

.rating-section {
  margin-bottom: 10px;
}

.rating-section span {
  display: inline-block;
  margin-right: 8px;
  font-weight: 500;
  color: var(--secondary-color);
}

.rating-stars {
  display: inline;
}

.star {
  font-size: 20px;
  color: var(--primary-color);
  cursor: pointer;
  transition: color 0.2s;
  opacity: 0.3;
}

.star.rated {
  opacity: 1;
  color: var(--primary-color);
}

.feedback-input {
  margin-top: 10px;
}

.feedback-input textarea {
  width: 100%;
  padding: 8px;
  border: 1px solid rgba(49, 130, 206, 0.2);
  border-radius: 4px;
  resize: vertical;
  box-sizing: border-box;
}

.feedback-submit-btn {
  margin-top: 5px;
  padding: 6px 12px;
  background: var(--accent-color);
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 12px;
}

.feedback-submit-btn:disabled {
  background: var(--primary-color);
  opacity: 0.5;
  cursor: not-allowed;
}

.history-sidebar {
  width: 100%;
  max-height: 260px;
  overflow-y: auto;
  background: white;
  border-bottom: 1px solid rgba(0, 0, 0, 0.1);
  padding: 10px 20px;
}

/* 当历史区打开时，让它占据更多高度，避免出现两个可滚动区域 */
.history-sidebar.history-full {
  /* 可视高度减去全局头部、聊天头部以及底部输入区的空间 */
  max-height: calc(100vh - var(--global-header-height) - var(--chat-header-height) - 120px);
  overflow-y: auto;
  display: block;
}

.chat-input-area {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  padding: 20px;
  background: white;
  border-top: 1px solid rgba(0, 0, 0, 0.1);
  z-index: 10;
}

.search-bar {
  display: flex;
  gap: 10px;
  margin-bottom: 10px;
}

.search-bar input {
  flex: 1;
  padding: 8px 12px;
  border: 1px solid rgba(49, 130, 206, 0.2);
  border-radius: 4px;
}

.search-btn, .close-btn {
  padding: 8px 15px;
  border: 1px solid rgba(49, 130, 206, 0.2);
  border-radius: 4px;
  background: white;
  cursor: pointer;
}

.input-container {
  display: flex;
  gap: 10px;
  margin-bottom: 15px;
}

input, textarea {
  flex: 1;
  padding: 12px 16px;
  border: 1px solid rgba(49, 130, 206, 0.2);
  border-radius: 24px;
  resize: none;
  min-height: 48px;
  max-height: 120px;
  font-family: inherit;
  background-color: white;
  transition: all 0.2s ease;
}

input:focus, textarea:focus {
  outline: none;
  border-color: var(--primary-color);
  box-shadow: 0 0 0 2px rgba(49, 130, 206, 0.1);
}

.send-button {
  padding: 12px 24px;
  background: var(--secondary-color);
  color: white;
  border: 1px solid var(--secondary-color);
  border-radius: 24px;
  cursor: pointer;
  white-space: nowrap;
  font-weight: 500;
  transition: all 0.2s ease;
}

.send-button:hover {
  background: var(--primary-color);
  border-color: var(--primary-color);
  transform: translateY(-1px);
}

.send-button:active {
  transform: translateY(0);
}

.send-button:disabled {
  background: var(--secondary-color);
  opacity: 0.6;
  cursor: not-allowed;
  transform: none;
}

.input-container {
  display: flex;
  align-items: center;
}

.model-selector {
  display: flex;
  align-items: center;
}

.model-selector select {
  padding: 5px 12px;
  border: 1px solid rgba(49, 130, 206, 0.25);
  border-radius: 6px;
  background: white;
  transition: all 0.2s ease;
  color: var(--secondary-color);
  font-size: 13px;
}

.model-selector select:hover, .model-selector select:focus {
  border-color: var(--primary-color);
  outline: none;
}

.history-btn {
  padding: 5px 14px;
  border: 1px solid rgba(49, 130, 206, 0.25);
  border-radius: 6px;
  background: white;
  cursor: pointer;
  font-size: 13px;
  transition: all 0.2s ease;
  color: var(--secondary-color);
}

.history-btn:hover {
  border-color: var(--primary-color);
  color: var(--primary-color);
}

.history-sidebar h3 {
  margin-top: 0;
  margin-bottom: 20px;
  padding-bottom: 10px;
  border-bottom: 1px solid rgba(0, 0, 0, 0.1);
  color: var(--secondary-color);
}

.history-filters {
  display: flex;
  gap: 10px;
  margin-bottom: 20px;
}

.filter-btn {
  flex: 1;
  padding: 8px;
  border: 1px solid rgba(49, 130, 206, 0.2);
  border-radius: 4px;
  background: white;
  cursor: pointer;
  font-size: 12px;
  color: var(--secondary-color);
}

.filter-btn.active {
  background: var(--primary-color);
  color: white;
  border-color: var(--primary-color);
}

.history-list {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

/* 非阻塞通知样式 */
.chat-notice {
  position: fixed;
  top: calc(var(--global-header-height, 64px) + 12px);
  right: 20px;
  padding: 10px 16px;
  border-radius: 6px;
  color: white;
  z-index: 500;
}
.chat-notice.success { background: var(--accent-color); }
.chat-notice.error { background: var(--primary-color); }
.chat-notice.warning { background: var(--primary-color); color: white; }

/* 删除确认小组件 */
.delete-area { display:flex; align-items:center; gap:8px; }
.delete-confirm { display:flex; gap:8px; align-items:center; }
.confirm-btn { background:var(--primary-color); color:white; border:none; padding:6px 10px; border-radius:4px; cursor:pointer; }
.cancel-btn { background:#fff; border:1px solid rgba(49, 130, 206, 0.2); padding:6px 10px; border-radius:4px; cursor:pointer; }

.delete-history-btn { background:transparent; border:none; cursor:pointer; font-size:16px; }

.history-item {
  display: flex;
  justify-content: space-between;
  padding: 12px;
  border: 1px solid rgba(49, 130, 206, 0.2);
  border-radius: 4px;
}

.history-content {
  flex: 1;
  cursor: pointer;
}

.history-question {
  font-weight: 500;
  color: var(--secondary-color);
  margin-bottom: 5px;
  line-height: 1.4;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.history-date {
  font-size: 12px;
  color: var(--secondary-color);
  margin-bottom: 5px;
}

.history-rating {
  font-size: 12px;
  color: var(--primary-color);
}

.history-rating .rated {
  color: var(--primary-color);
}

.delete-history-btn {
  align-self: flex-start;
  background: none;
  border: none;
  font-size: 16px;
  cursor: pointer;
  color: var(--secondary-color);
  padding: 0 5px;
}

.delete-history-btn:hover {
  color: var(--primary-color);
}

.typing-indicator {
  display: flex;
  gap: 4px;
  padding: 12px 16px;
  background-color: rgba(49, 130, 206, 0.1);
  border-radius: 18px;
}

.typing-indicator span {
  width: 8px;
  height: 8px;
  background-color: var(--primary-color);
  border-radius: 50%;
  display: inline-block;
  animation: typing 1.4s infinite ease-in-out both;
}

.typing-indicator span:nth-child(1) {
  animation-delay: -0.32s;
}

.typing-indicator span:nth-child(2) {
  animation-delay: -0.16s;
}

@keyframes typing {
  0%, 80%, 100% {
    transform: scale(0.8);
    opacity: 0.5;
  }
  40% {
    transform: scale(1);
    opacity: 1;
  }
}

/* 深色主题样式 - 简化为三种颜色 */
:deep(#app.dark) .chat-header {
  background: var(--secondary-color);
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

:deep(#app.dark) .chat-header h2,
:deep(#app.dark) .chat-header p {
  color: white;
}

:deep(#app.dark) .avatar-user {
  background: rgba(255, 255, 255, 0.2);
}

:deep(#app.dark) .avatar-bot {
  background: var(--primary-color);
}

:deep(#app.dark) .chat-messages {
  background-color: var(--secondary-color);
}

:deep(#app.dark) .message.assistant .message-text-content {
  background-color: rgba(255, 255, 255, 0.1);
  color: white;
}

:deep(#app.dark) .source-documents {
  background-color: rgba(255, 255, 255, 0.08);
  border-left-color: #60a5fa;
}

:deep(#app.dark) .source-documents summary,
:deep(#app.dark) .source-documents ul {
  color: #e5e7eb;
}

:deep(#app.dark) .source-item {
  background: rgba(0, 0, 0, 0.2);
  border-color: rgba(255, 255, 255, 0.1);
}

:deep(#app.dark) .source-content {
  color: #d1d5db;
}

:deep(#app.dark) .feedback-section {
  background-color: rgba(255, 255, 255, 0.1);
}

:deep(#app.dark) .rating-section span {
  color: white;
}

:deep(#app.dark) .history-sidebar {
  background: var(--secondary-color);
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

:deep(#app.dark) .history-sidebar h3 {
  color: white;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

:deep(#app.dark) .chat-input-area {
  background: var(--secondary-color);
  border-top: 1px solid rgba(255, 255, 255, 0.1);
}

:deep(#app.dark) .search-bar input,
:deep(#app.dark) .search-btn,
:deep(#app.dark) .close-btn,
:deep(#app.dark) input,
:deep(#app.dark) textarea,
:deep(#app.dark) .model-selector select,
:deep(#app.dark) .history-btn {
  background: var(--secondary-color);
  border-color: rgba(255, 255, 255, 0.2);
  color: white;
}

:deep(#app.dark) .model-selector label {
  color: white;
}

:deep(#app.dark) .history-item {
  background: var(--secondary-color);
  border-color: rgba(255, 255, 255, 0.2);
}

:deep(#app.dark) .history-question,
:deep(#app.dark) .history-date {
  color: white;
}

:deep(#app.dark) .cancel-btn {
  background: var(--secondary-color);
  border-color: rgba(255, 255, 255, 0.2);
  color: white;
}
</style>