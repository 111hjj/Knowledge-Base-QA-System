<template>
  <div class="admin-container">
    <!-- 侧边导航栏 -->
    <aside class="sidebar">
      <nav class="nav-list">
        <li 
          v-for="item in navItems" 
          :key="item.id" 
          :class="{ active: activeTab === item.id }"
          @click="activeTab = item.id"
        >
          <span :class="['nav-icon', 'icon-' + item.icon]"></span>
          <span class="nav-text">{{ item.name }}</span>
        </li>
      </nav>
    </aside>

    <!-- 主内容区域 -->
    <main class="main-content">
      <!-- 顶部操作栏 -->
      <header class="content-header">
        <h1>{{ activeNavItem.name }}</h1>
        <div class="header-actions">
          <button 
            v-if="activeTab === 'knowledge'" 
            @click="showUploadModal = true"
            class="upload-btn"
          >
            上传文件
          </button>
          <button 
            v-if="activeTab === 'settings'" 
            @click="saveSettings"
            class="save-btn"
          >
            保存设置
          </button>
          <button 
            v-if="activeTab === 'settings'" 
            @click="resetSettings"
            class="reset-btn"
          >
            重置
          </button>
        </div>
      </header>

      <!-- 统计卡片区域 -->
      <section v-if="activeTab === 'dashboard'" class="stats-section">
        <h2>系统统计</h2>
        <div class="stats-grid">
          <div class="stat-card">
            <div class="stat-value">{{ stats.total_files }}</div>
            <div class="stat-label">知识库文件总数</div>
          </div>
          <div class="stat-card">
            <div class="stat-value">{{ stats.pending_files }}</div>
            <div class="stat-label">待处理文件</div>
          </div>
          <div class="stat-card">
            <div class="stat-value">{{ stats.processed_files }}</div>
            <div class="stat-label">已处理文件</div>
          </div>
          <div class="stat-card">
            <div class="stat-value">{{ stats.total_questions }}</div>
            <div class="stat-label">总提问数</div>
          </div>
        </div>
      </section>

      <!-- 知识库管理 -->
      <section v-if="activeTab === 'knowledge'" class="knowledge-section">
        <!-- 搜索和筛选 -->
        <div class="search-filter">
          <div class="search-bar">
            <input 
              type="text" 
              v-model="searchQuery" 
              placeholder="搜索文件名或状态..."
              @input="searchFiles"
            >
            <select v-model="selectedStatus" @change="searchFiles" class="search-type-select">
              <option value="">全部状态</option>
              <option value="pending">待处理</option>
              <option value="processed">已处理</option>
              <option value="failed">处理失败</option>
            </select>
            <button @click="searchFiles" class="search-btn">搜索</button>
            <button @click="resetSearch" class="reset-btn">重置</button>
          </div>
        </div>

        <!-- 文件列表 -->
        <div class="table-container">
          <h2>知识库文件管理</h2>
          <table class="data-table">
            <thead>
              <tr>
                <th>文件名</th>
                <th>状态</th>
                <th>上传时间</th>
                <th>处理时间</th>
                <th>操作</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="file in filteredFiles" :key="file.id">
                <td>{{ file.filename }}</td>
                <td>
                  <span :class="['status', file.status]">
                    {{ file.status === 'pending' ? '待处理' : 
                       file.status === 'processed' ? '已处理' : '处理失败' }}
                  </span>
                </td>
                <td>{{ formatDate(file.created_at) }}</td>
                <td>{{ file.processed_at ? formatDate(file.processed_at) : '-' }}</td>
                <td class="actions">
                  <button 
                    @click="deleteFile(file.id)" 
                    class="delete-btn"
                    :disabled="isDeleting"
                  >
                    删除
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
          <div v-if="filteredFiles.length === 0" class="empty-state">
            没有找到匹配的文件
          </div>
        </div>

        <!-- 文件上传模态框 -->
        <div v-if="showUploadModal" class="modal-overlay" @click.self="showUploadModal = false">
          <div class="modal">
            <div class="modal-header">
              <h3>上传知识库文件</h3>
              <button @click="showUploadModal = false" class="close-btn">&times;</button>
            </div>
            <div class="modal-body">
              <form @submit.prevent="handleUpload">
                <div class="file-upload">
                  <label for="file" class="file-label">选择文件</label>
                  <input 
                    type="file" 
                    id="file" 
                    ref="fileInput"
                    multiple
                    accept=".txt,.pdf,.docx,.xlsx"
                    @change="handleFileChange"
                  >
                  <div v-if="selectedFiles.length > 0" class="selected-files">
                    <div 
                      v-for="(file, index) in selectedFiles" 
                      :key="index"
                      class="file-item"
                    >
                      {{ file.name }}
                      <button 
                        type="button" 
                        @click="removeFile(index)"
                        class="remove-file-btn"
                      >
                        &times;
                      </button>
                    </div>
                  </div>
                </div>
                <div class="upload-actions">
                  <button type="submit" :disabled="isUploading" class="upload-btn">
                    {{ isUploading ? '上传中...' : '开始上传' }}
                  </button>
                  <button type="button" @click="showUploadModal = false" class="cancel-btn">
                    取消
                  </button>
                </div>
              </form>
            </div>
          </div>
        </div>
      </section>

      <!-- 对话管理 -->
      <section v-if="activeTab === 'conversations'" class="conversations-section">
        <!-- 搜索和筛选 -->
        <div class="search-filter">
          <div class="search-bar">
            <input 
              type="text" 
              v-model="searchQuery" 
              placeholder="搜索问题或答案..."
              @input="searchConversations"
            >
            <select v-model="selectedConversationStatus" @change="searchConversations" class="search-type-select">
              <option value="">全部状态</option>
              <option value="pending">待处理</option>
              <option value="completed">已完成</option>
            </select>
            <button @click="searchConversations" class="search-btn">搜索</button>
            <button @click="resetSearch" class="reset-btn">重置</button>
          </div>
        </div>

        <!-- 对话列表 -->
        <div class="table-container">
          <h2>对话记录管理</h2>
          <table class="data-table">
            <thead>
              <tr>
                <th>问题</th>
                <th>答案</th>
                <th>状态</th>
                <th>创建时间</th>
                <th>评分</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="conv in filteredConversations" :key="conv.id">
                <td class="question-cell">{{ conv.question }}</td>
                <td class="answer-cell">{{ conv.answer }}</td>
                <td>
                  <span :class="['status', conv.status]">
                    {{ conv.status === 'pending' ? '待处理' : '已完成' }}
                  </span>
                </td>
                <td>{{ formatDate(conv.created_at) }}</td>
                <td>
                  <div class="rating" v-if="conv.rating">
                    <span class="star" v-for="n in 5" :key="n" :class="{ filled: n <= conv.rating }">{{ n <= conv.rating ? '★' : '☆' }}</span>
                    <span class="rating-text">{{ conv.rating }}</span>
                  </div>
                  <span v-else class="no-rating">未评分</span>
                </td>
              </tr>
            </tbody>
          </table>
          <div v-if="filteredConversations.length === 0" class="empty-state">
            没有找到匹配的对话记录
          </div>
        </div>
      </section>

      <!-- 系统设置 -->
      <section v-if="activeTab === 'settings'" class="settings-section">
        <div class="settings-container">
          <h2>系统设置</h2>
          <!-- RAG设置 -->
          <div class="setting-card">
            <h3 class="setting-title">RAG配置</h3>
            <div class="setting-item">
              <label for="top_k">检索文档数量 (Top K):</label>
              <input 
                type="number" 
                id="top_k" 
                v-model.number="ragConfig.top_k"
                min="1"
                max="20"
              >
            </div>
            <div class="setting-item">
              <label for="similarity_threshold">相似度阈值:</label>
              <input 
                type="number" 
                id="similarity_threshold" 
                v-model.number="ragConfig.similarity_threshold"
                step="0.01"
                min="0"
                max="1"
              >
            </div>
            <div class="setting-item">
              <label>支持的文件类型:</label>
              <div class="file-type-list">
                <div 
                  v-for="type in fileTypes" 
                  :key="type.id"
                  :class="['file-type-item', { active: type.enabled }]"
                  @click="toggleFileType(type.id)"
                >
                  {{ type.name }}
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>
    </main>

    <!-- 通知消息 -->
    <div v-if="notification.visible" :class="['notification', notification.type]">
      {{ notification.message }}
      <button @click="notification.visible = false" class="close-notification">&times;</button>
    </div>
  </div>
</template>

<script>
import { api } from '@/api';

export default {
  name: 'AdminView',
  data() {
    return {
      activeTab: 'dashboard',
      showUploadModal: false,
      selectedFiles: [],
      isUploading: false,
      isDeleting: false,
      searchQuery: '',
      selectedStatus: '',
      selectedConversationStatus: '',
      knowledgeFiles: [],
      conversations: [],
      stats: {
        total_files: 0,
        pending_files: 0,
        processed_files: 0,
        total_questions: 0
      },
      ragConfig: {
        top_k: 5,
        similarity_threshold: 0.7,
        file_types: ['txt', 'pdf', 'docx', 'xlsx']
      },
      fileTypes: [
        { id: 'txt', name: '文本文件 (.txt)', enabled: true },
        { id: 'pdf', name: 'PDF文件 (.pdf)', enabled: true },
        { id: 'docx', name: 'Word文件 (.docx)', enabled: true },
        { id: 'xlsx', name: 'Excel文件 (.xlsx)', enabled: true }
      ],
      notification: {
        visible: false,
        message: '',
        type: 'success'
      },
      navItems: [
        { id: 'dashboard', name: '仪表盘', icon: 'dash' },
        { id: 'knowledge', name: '知识库管理', icon: 'kb' },
        { id: 'conversations', name: '对话管理', icon: 'chat' },
        { id: 'settings', name: '系统设置', icon: 'setting' }
      ]
    };
  },
  computed: {
    activeNavItem() {
      return this.navItems.find(item => item.id === this.activeTab) || this.navItems[0];
    },
    filteredFiles() {
      let result = [...this.knowledgeFiles];
      
      // 按搜索词筛选
      if (this.searchQuery) {
        const query = this.searchQuery.toLowerCase();
        result = result.filter(file => 
          file.filename.toLowerCase().includes(query) ||
          file.status.toLowerCase().includes(query)
        );
      }
      
      // 按状态筛选
      if (this.selectedStatus) {
        result = result.filter(file => file.status === this.selectedStatus);
      }
      
      return result;
    },
    filteredConversations() {
      let result = [...this.conversations];
      
      // 按搜索词筛选
      if (this.searchQuery) {
        const query = this.searchQuery.toLowerCase();
        result = result.filter(conv => 
          conv.question.toLowerCase().includes(query) ||
          (conv.answer && conv.answer.toLowerCase().includes(query))
        );
      }
      
      // 按状态筛选
      if (this.selectedConversationStatus) {
        result = result.filter(conv => conv.status === this.selectedConversationStatus);
      }
      
      return result;
    }
  },
  mounted() {
    this.loadData();
    this.loadRagConfig();
  },
  methods: {
    loadData() {
      this.loadKnowledgeFiles();
      this.loadConversations();
      this.loadStats();
    },
    
    async loadKnowledgeFiles() {
      try {
        const response = await api.getKnowledgeFiles();
        if (response.data.status === 'success') {
          this.knowledgeFiles = response.data.files || [];
        }
      } catch (error) {
        console.error('加载知识库文件失败:', error);
        this.showNotification('加载知识库文件失败', 'error');
      }
    },
    
    async loadConversations() {
      try {
        const response = await api.getConversations();
        if (response.data.status === 'success') {
          this.conversations = response.data.conversations || [];
        }
      } catch (error) {
        console.error('加载对话记录失败:', error);
        this.showNotification('加载对话记录失败', 'error');
      }
    },
    
    async loadStats() {
      try {
        const response = await api.getStats();
        if (response.data.status === 'success') {
          this.stats = response.data.stats || this.stats;
        }
      } catch (error) {
        console.error('加载统计数据失败:', error);
      }
    },
    
    async loadRagConfig() {
      try {
        const response = await api.getRagConfig();
        if (response.data.status === 'success') {
          const data = response.data.data || {};
          this.ragConfig = {
            top_k: data.k || 4,
            similarity_threshold: data.threshold || 0.5,
            file_types: ['txt', 'pdf', 'docx', 'xlsx']
          };
          this.updateFileTypesFromConfig();
        }
      } catch (error) {
        console.error('加载RAG配置失败:', error);
      }
    },
    
    updateFileTypesFromConfig() {
      this.fileTypes.forEach(type => {
        type.enabled = this.ragConfig.file_types.includes(type.id);
      });
    },
    
    async saveSettings() {
      try {
        const response = await api.saveRagConfig({
          k: this.ragConfig.top_k,
          threshold: this.ragConfig.similarity_threshold
        });
        if (response.data.status === 'success') {
          this.showNotification('设置保存成功', 'success');
        }
      } catch (error) {
        console.error('保存设置失败:', error);
        this.showNotification('保存设置失败', 'error');
      }
    },
    
    resetSettings() {
      this.ragConfig = {
        top_k: 4,
        similarity_threshold: 0.5,
        file_types: ['txt', 'pdf', 'docx', 'xlsx']
      };
      this.updateFileTypesFromConfig();
      this.showNotification('设置已重置为默认值', 'info');
    },
    
    handleFileChange(event) {
      this.selectedFiles = [...event.target.files];
    },
    
    removeFile(index) {
      this.selectedFiles.splice(index, 1);
    },
    
    async handleUpload() {
      if (this.selectedFiles.length === 0) {
        this.showNotification('请选择要上传的文件', 'warning');
        return;
      }
      
      this.isUploading = true;
      
      try {
        const formData = new FormData();
        for (const file of this.selectedFiles) {
          formData.append('files', file);
        }
        
        const response = await api.uploadFiles(formData);
        
        if (response.data.status === 'success') {
          this.showNotification(`成功上传 ${this.selectedFiles.length} 个文件`, 'success');
          this.showUploadModal = false;
          this.selectedFiles = [];
          this.loadKnowledgeFiles();
          this.loadStats();
          // 清空文件输入
          if (this.$refs.fileInput) {
            this.$refs.fileInput.value = '';
          }
        }
      } catch (error) {
        console.error('上传文件失败:', error);
        this.showNotification('上传文件失败', 'error');
      } finally {
        this.isUploading = false;
      }
    },
    
    async deleteFile(fileId) {
      if (confirm('确定要删除这个文件吗？')) {
        this.isDeleting = true;
        try {
          const response = await api.deleteKnowledgeFile(fileId);
          if (response.data.status === 'success') {
            this.showNotification('文件删除成功', 'success');
            this.loadKnowledgeFiles();
            this.loadStats();
          }
        } catch (error) {
          console.error('删除文件失败:', error);
          this.showNotification('删除文件失败', 'error');
        } finally {
          this.isDeleting = false;
        }
      }
    },
    
    toggleFileType(typeId) {
      const type = this.fileTypes.find(t => t.id === typeId);
      if (type) {
        type.enabled = !type.enabled;
      }
    },
    
    searchFiles() {
      // 筛选逻辑在computed属性中处理
    },
    
    searchConversations() {
      // 筛选逻辑在computed属性中处理
    },
    
    resetSearch() {
      this.searchQuery = '';
      this.selectedStatus = '';
      this.selectedConversationStatus = '';
    },
    
    formatDate(dateString) {
      if (!dateString) return '';
      const date = new Date(dateString);
      return date.toLocaleString();
    },
    
    showNotification(message, type = 'success', duration = 3000) {
      this.notification = {
        visible: true,
        message,
        type
      };
      
      setTimeout(() => {
        this.notification.visible = false;
      }, duration);
    }
  }
};
</script>

<style scoped>
.admin-container {
  display: flex;
  height: 100vh;
  overflow: hidden;
  background-color: white;
}

/* 侧边导航栏 */
.sidebar {
  width: 240px;
  background-color: white;
  border-right: 1px solid rgba(0, 0, 0, 0.1);
  display: flex;
  flex-direction: column;
}

.nav-list {
  list-style: none;
  padding: 0;
  margin: 0;
  flex: 1;
}

.nav-list li {
  display: flex;
  align-items: center;
  padding: 16px 20px;
  cursor: pointer;
  transition: all 0.2s ease;
  color: var(--secondary-color);
  border-bottom: 1px solid rgba(0, 0, 0, 0.05);
}

.nav-list li:hover {
  background-color: rgba(49, 130, 206, 0.05);
  color: var(--primary-color);
}

.nav-list li.active {
  background-color: rgba(49, 130, 206, 0.1);
  color: var(--primary-color);
  border-right: 3px solid var(--primary-color);
}

.nav-icon {
  font-size: 0;
  width: 22px;
  height: 22px;
  display: inline-block;
  position: relative;
}

.icon-dash::before { content: ''; display: block; width: 15px; height: 12px; border: 2px solid var(--secondary-color); border-radius: 2px; position: absolute; top: 5px; left: 3.5px; box-sizing: border-box; }
.icon-dash::after { content: ''; position: absolute; top: 9px; left: 6px; width: 3px; height: 3px; background: var(--primary-color); border-radius: 1px; box-shadow: 6px 0 0 var(--primary-color), 0 -5px 0 var(--accent-color), 6px -5px 0 var(--accent-color); }

.icon-kb::before { content: ''; display: block; width: 16px; height: 12px; border: 2px solid var(--secondary-color); border-radius: 2px; position: absolute; top: 5px; left: 3px; box-sizing: border-box; background: linear-gradient(180deg, transparent 55%, rgba(49,130,206,.12) 55%); }

.icon-chat::before { content: ''; display: block; width: 16px; height: 13px; border: 2px solid var(--secondary-color); border-radius: 10px 10px 10px 4px; position: absolute; top: 3px; left: 3px; box-sizing: border-box; }
.icon-chat::after { content: ''; position: absolute; bottom: 2px; left: 4px; width: 6px; height: 5px; border: 2px solid var(--secondary-color); border-top: none; border-radius: 0 0 7px 7px; }

.icon-setting::before { content: ''; display: block; width: 15px; height: 15px; border: 2px solid var(--secondary-color); border-radius: 50%; position: absolute; top: 3.5px; left: 3.5px; box-sizing: border-box; }
.icon-setting::after { content: ''; position: absolute; top: 10px; left: 10px; width: 3px; height: 3px; background: var(--secondary-color); border-radius: 50%; }

.nav-text {
  font-size: 14px;
  font-weight: 500;
}

/* 主内容区域 */
.main-content {
  flex: 1;
  padding: 20px;
  overflow-y: auto;
  background-color: white;
}

/* 内容头部 */
.content-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
  padding-bottom: 12px;
  border-bottom: 1px solid rgba(0, 0, 0, 0.1);
}

.content-header h1 {
  margin: 0;
  color: var(--secondary-color);
  font-size: 24px;
}

.header-actions {
  display: flex;
  gap: 12px;
}

/* 统计卡片 */
.stats-section {
  margin-bottom: 32px;
}

.stats-section h2 {
  margin: 0 0 16px 0;
  color: var(--secondary-color);
  font-size: 18px;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 20px;
}

.stat-card {
  background-color: white;
  padding: 20px;
  border-radius: 8px;
  border: 1px solid rgba(0, 0, 0, 0.1);
  text-align: center;
}

.stat-value {
  font-size: 36px;
  font-weight: bold;
  color: var(--secondary-color);
  margin-bottom: 8px;
}

.stat-label {
  font-size: 14px;
  color: var(--secondary-color);
}

/* 搜索和筛选 */
.search-filter {
  margin-bottom: 24px;
}

.search-bar {
  display: flex;
  gap: 12px;
  align-items: center;
}

.search-bar input,
.search-type-select {
  padding: 8px 12px;
  border: 1px solid rgba(49, 130, 206, 0.2);
  border-radius: 4px;
  font-size: 14px;
}

.search-bar input {
  flex: 1;
}

/* 表格容器 */
.table-container {
  background-color: white;
  border-radius: 8px;
  border: 1px solid rgba(0, 0, 0, 0.1);
  overflow: hidden;
}

.table-container h2 {
  margin: 0;
  padding: 16px 20px;
  color: var(--secondary-color);
  font-size: 18px;
  border-bottom: 1px solid rgba(0, 0, 0, 0.1);
}

/* 数据表格 */
.data-table {
  width: 100%;
  border-collapse: collapse;
}

.data-table th,
.data-table td {
  padding: 12px 20px;
  text-align: left;
  border-bottom: 1px solid rgba(0, 0, 0, 0.05);
}

.data-table th {
  background-color: rgba(0, 0, 0, 0.02);
  font-weight: 500;
  color: var(--secondary-color);
}

.data-table td {
  color: var(--secondary-color);
}

.data-table tr:hover {
  background-color: rgba(49, 130, 206, 0.02);
}

/* 问题和答案单元格 */
.question-cell,
.answer-cell {
  max-width: 250px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

/* 状态标签 */
.status {
  padding: 4px 8px;
  border-radius: 4px;
  font-size: 12px;
  font-weight: 500;
}

.status.processed,
.status.completed {
  background-color: rgba(49, 130, 206, 0.1);
  color: var(--primary-color);
}

.status.processing,
.status.pending {
  background-color: rgba(49, 130, 206, 0.1);
  color: var(--primary-color);
}

.status.failed {
  background-color: rgba(49, 130, 206, 0.1);
  color: var(--primary-color);
}

/* 评分 */
.rating {
  display: flex;
  align-items: center;
  gap: 4px;
}

.star {
  font-size: 16px;
  color: var(--primary-color);
  opacity: 0.3;
}

.star.filled {
  opacity: 1;
}

.rating-text {
  margin-left: 8px;
  font-size: 14px;
  color: var(--secondary-color);
}

.no-rating {
  color: var(--secondary-color);
  font-size: 14px;
  opacity: 0.6;
}

/* 操作按钮 */
.actions {
  display: flex;
  gap: 8px;
}

/* 空状态 */
.empty-state {
  padding: 40px 20px;
  text-align: center;
  color: var(--secondary-color);
  opacity: 0.6;
}

/* 设置部分 */
.settings-container {
  background-color: white;
  border-radius: 8px;
  border: 1px solid rgba(0, 0, 0, 0.1);
  overflow: hidden;
}

.setting-card {
  padding: 20px;
  border-bottom: 1px solid rgba(0, 0, 0, 0.1);
}

.setting-title {
  margin: 0 0 20px 0;
  padding-bottom: 10px;
  border-bottom: 1px solid rgba(0, 0, 0, 0.1);
  color: var(--secondary-color);
  font-size: 16px;
}

.setting-item {
  margin-bottom: 16px;
  display: flex;
  align-items: center;
  gap: 16px;
}

.setting-item label {
  width: 150px;
  font-weight: 500;
  color: var(--secondary-color);
}

.setting-item input,
.setting-item select {
  flex: 1;
  padding: 8px 12px;
  border: 1px solid rgba(49, 130, 206, 0.2);
  border-radius: 4px;
  font-size: 14px;
  color: var(--secondary-color);
}

/* 文件类型列表 */
.file-type-list {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}

.file-type-item {
  padding: 8px 16px;
  border: 1px solid rgba(49, 130, 206, 0.2);
  border-radius: 20px;
  font-size: 14px;
  cursor: pointer;
  transition: all 0.2s ease;
  background-color: white;
  color: var(--secondary-color);
}

.file-type-item:hover {
  border-color: var(--primary-color);
}

.file-type-item.active {
  background-color: var(--primary-color);
  color: white;
  border-color: var(--primary-color);
}

/* 模态框 */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-color: rgba(0, 0, 0, 0.5);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 1000;
}

.modal {
  background-color: white;
  border-radius: 8px;
  width: 90%;
  max-width: 500px;
  max-height: 80vh;
  overflow: hidden;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 20px;
  border-bottom: 1px solid rgba(0, 0, 0, 0.1);
}

.modal-header h3 {
  margin: 0;
  color: var(--secondary-color);
  font-size: 18px;
}

.close-btn {
  background: none;
  border: none;
  font-size: 24px;
  cursor: pointer;
  color: var(--secondary-color);
  padding: 0;
  width: 30px;
  height: 30px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.modal-body {
  padding: 20px;
}

/* 文件上传 */
.file-upload {
  margin-bottom: 20px;
}

.file-label {
  display: block;
  margin-bottom: 8px;
  font-weight: 500;
  color: var(--secondary-color);
}

input[type="file"] {
  margin-bottom: 12px;
}

.selected-files {
  margin-top: 12px;
  max-height: 150px;
  overflow-y: auto;
  border: 1px solid rgba(49, 130, 206, 0.2);
  border-radius: 4px;
  padding: 12px;
}

.file-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 6px 0;
  border-bottom: 1px solid rgba(0, 0, 0, 0.05);
  color: var(--secondary-color);
}

.file-item:last-child {
  border-bottom: none;
}

.remove-file-btn {
  background: none;
  border: none;
  color: var(--primary-color);
  cursor: pointer;
  font-size: 18px;
  padding: 0;
  width: 24px;
  height: 24px;
  display: flex;
  align-items: center;
  justify-content: center;
}

/* 操作按钮 */
.upload-btn,
.save-btn,
.reset-btn,
.search-btn,
.delete-btn {
  padding: 8px 16px;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-weight: 500;
  transition: all 0.2s ease;
}

.upload-btn,
.save-btn,
.search-btn {
  background-color: var(--primary-color);
  color: white;
}

.upload-btn:hover,
.save-btn:hover,
.search-btn:hover {
  opacity: 0.9;
}

.reset-btn {
  background-color: white;
  color: var(--secondary-color);
  border: 1px solid rgba(49, 130, 206, 0.2);
}

.reset-btn:hover {
  border-color: var(--primary-color);
  color: var(--primary-color);
}

.delete-btn {
  background-color: var(--primary-color);
  color: white;
}

.delete-btn:hover {
  opacity: 0.9;
}

.delete-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

/* 通知样式 */
.notification {
  position: fixed;
  bottom: 20px;
  right: 20px;
  padding: 12px 20px;
  border-radius: 6px;
  color: white;
  z-index: 2000;
  display: flex;
  align-items: center;
  gap: 12px;
}

.notification.success {
  background-color: var(--accent-color);
}

.notification.error {
  background-color: var(--primary-color);
}

.notification.warning {
  background-color: var(--primary-color);
}

.notification.info {
  background-color: var(--primary-color);
}

.close-notification {
  background: none;
  border: none;
  color: white;
  font-size: 20px;
  cursor: pointer;
  padding: 0;
  width: 24px;
  height: 24px;
  display: flex;
  align-items: center;
  justify-content: center;
}

/* 深色主题样式 - 简化为三种颜色 */
:deep(#app.dark) .admin-container {
  background-color: var(--secondary-color);
}

:deep(#app.dark) .sidebar {
  background-color: var(--secondary-color);
  border-right: 1px solid rgba(255, 255, 255, 0.1);
}

:deep(#app.dark) .nav-list li {
  color: white;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

:deep(#app.dark) .nav-list li:hover {
  background-color: rgba(255, 255, 255, 0.05);
}

:deep(#app.dark) .nav-list li.active {
  background-color: rgba(49, 130, 206, 0.2);
  border-right: 3px solid var(--primary-color);
}

:deep(#app.dark) .icon-dash::before { border-color: white; }
:deep(#app.dark) .icon-dash::after { background: var(--primary-color); box-shadow: 6px 0 0 var(--primary-color), 0 -5px 0 var(--accent-color), 6px -5px 0 var(--accent-color); }
:deep(#app.dark) .icon-kb::before { border-color: white; }
:deep(#app.dark) .icon-chat::before,
:deep(#app.dark) .icon-chat::after { border-color: white; }
:deep(#app.dark) .icon-setting::before { border-color: white; }
:deep(#app.dark) .icon-setting::after { background: white; }

:deep(#app.dark) .main-content {
  background-color: var(--secondary-color);
}

:deep(#app.dark) .content-header {
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

:deep(#app.dark) .content-header h1 {
  color: white;
}

:deep(#app.dark) .stats-section h2 {
  color: white;
}

:deep(#app.dark) .stat-card {
  background-color: var(--secondary-color);
  border: 1px solid rgba(255, 255, 255, 0.1);
}

:deep(#app.dark) .stat-value,
:deep(#app.dark) .stat-label {
  color: white;
}

:deep(#app.dark) .table-container {
  background-color: var(--secondary-color);
  border: 1px solid rgba(255, 255, 255, 0.1);
}

:deep(#app.dark) .table-container h2 {
  color: white;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

:deep(#app.dark) .data-table th {
  background-color: rgba(255, 255, 255, 0.05);
  color: white;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

:deep(#app.dark) .data-table td {
  color: white;
  border-bottom: 1px solid rgba(255, 255, 255, 0.05);
}

:deep(#app.dark) .data-table tr:hover {
  background-color: rgba(255, 255, 255, 0.05);
}

:deep(#app.dark) .search-bar input,
:deep(#app.dark) .search-type-select {
  background-color: var(--secondary-color);
  border-color: rgba(255, 255, 255, 0.2);
  color: white;
}

:deep(#app.dark) .setting-card {
  background-color: var(--secondary-color);
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

:deep(#app.dark) .setting-title {
  color: white;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

:deep(#app.dark) .setting-item label {
  color: white;
}

:deep(#app.dark) .setting-item input,
:deep(#app.dark) .setting-item select {
  background-color: var(--secondary-color);
  border-color: rgba(255, 255, 255, 0.2);
  color: white;
}

:deep(#app.dark) .file-type-item {
  background-color: var(--secondary-color);
  border-color: rgba(255, 255, 255, 0.2);
  color: white;
}

:deep(#app.dark) .modal {
  background-color: var(--secondary-color);
}

:deep(#app.dark) .modal-header {
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

:deep(#app.dark) .modal-header h3 {
  color: white;
}

:deep(#app.dark) .close-btn {
  color: white;
}

:deep(#app.dark) .file-label {
  color: white;
}

:deep(#app.dark) .file-item {
  color: white;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}
</style>