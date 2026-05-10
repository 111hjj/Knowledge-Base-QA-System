<template>
  <div class="knowledge-base">
    <h1>AI知识库系统</h1>
    
    <div class="dashboard">
      <div class="stats">
        <div class="stat-item">
          <div class="stat-icon">📚</div>
          <div class="stat-info">
            <p class="stat-value">{{ stats.totalFiles }}</p>
            <p class="stat-label">知识库文件数</p>
          </div>
        </div>
        <div class="stat-item">
          <div class="stat-icon">❓</div>
          <div class="stat-info">
            <p class="stat-value">{{ stats.totalQuestions }}</p>
            <p class="stat-label">总提问数</p>
          </div>
        </div>
        <div class="stat-item">
          <div class="stat-icon">✅</div>
          <div class="stat-info">
            <p class="stat-value">{{ stats.processedFiles }}</p>
            <p class="stat-label">已处理文件</p>
          </div>
        </div>
        <div class="stat-item">
          <div class="stat-icon">⭐</div>
          <div class="stat-info">
            <p class="stat-value">{{ stats.completedConversations }}</p>
            <p class="stat-label">已完成对话</p>
          </div>
        </div>
      </div>
    </div>

    <div class="knowledge-management">
      <div class="upload-section">
        <h3>上传知识库文件</h3>

        <div class="upload-area" @dragover="handleDragOver" @drop="handleDrop" @dragleave="handleDragLeave">
          <input type="file" ref="fileInput" @change="onFileSelect" style="display: none;" multiple accept=".pdf,.doc,.docx,.txt" />
          <div class="upload-content" @click="$refs.fileInput.click()">
            <div class="upload-icon">📁</div>
            <p>点击或拖拽文件到此处上传</p>
            <p class="upload-hint">支持 PDF, DOC, DOCX, TXT 格式</p>
            <button class="upload-btn">选择文件</button>
          </div>
        </div>
      </div>

      <div class="knowledge-files-list">
        <h3>知识库文件</h3>
        <div class="file-filters">
          <button :class="['filter-btn', { active: activeFilter === 'all' }]" @click="setActiveFilter('all')">全部</button>
          <button :class="['filter-btn', { active: activeFilter === 'pdf' }]" @click="setActiveFilter('pdf')">PDF</button>
          <button :class="['filter-btn', { active: activeFilter === 'txt' }]" @click="setActiveFilter('txt')">TXT</button>
        </div>
        
        <table class="file-table">
          <thead>
            <tr>
              <th>文件名</th>
              <th>类型</th>
              <th>大小</th>
              <th>上传时间</th>
              <th>状态</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="file in filteredFiles" :key="file.id">
              <td>{{ file.filename }}</td>
              <td>{{ file.file_type }}</td>
              <td>{{ formatFileSize(file.file_size) }}</td>
              <td>{{ formatDate(file.uploaded_at) }}</td>
              <td>
                <span :class="['status', file.status]">
                  {{ file.status === 'processed' ? '已处理' : file.status === 'uploaded' ? '已上传' : '处理中' }}
                </span>
              </td>
              <td>
                <button @click="deleteFile(file.id)" class="action-btn delete">删除</button>
              </td>
            </tr>
          </tbody>
        </table>
        <div v-if="filteredFiles.length === 0" class="empty-state">
          暂无知识库文件，请上传文档
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { api } from '@/api';

export default {
  name: 'KnowledgeBaseView',
  data() {
    return {
      knowledgeFiles: [],
      stats: {
        totalFiles: 0,
        totalQuestions: 0,
        processedFiles: 0,
        completedConversations: 0
      },
      activeFilter: 'all',
      dragOver: false
    };
  },
  computed: {
    filteredFiles() {
      if (this.activeFilter === 'all') {
        return this.knowledgeFiles;
      }
      return this.knowledgeFiles.filter(file => file.file_type === this.activeFilter);
    }
  },
  async mounted() {
    await this.loadKnowledgeFiles();
    await this.loadStats();
  },
  methods: {
    async loadKnowledgeFiles() {
      try {
        const response = await api.listKnowledgeFiles();
        if (response.data.status === 'success') {
          this.knowledgeFiles = response.data.files;
        }
      } catch (error) {
        console.error('加载知识库文件失败:', error);
      }
    },
    async loadStats() {
      try {
        const response = await api.getStats();
        if (response.data.status === 'success') {
          const s = response.data.stats;
          this.stats = {
            totalFiles: s.total_files || 0,
            totalQuestions: s.total_questions || 0,
            processedFiles: s.processed_files || 0,
            completedConversations: s.completed_conversations || 0
          };
        }
      } catch (error) {
        console.error('加载统计数据失败:', error);
      }
    },
    async onFileSelect(event) {
      const files = Array.from(event.target.files);
      await this.uploadFiles(files);
    },
    async uploadFiles(files) {
      const formData = new FormData();
      for (let file of files) {
        formData.append('files', file);
      }
      
      try {
        const response = await api.uploadFiles(formData);
        
        if (response.data.status === 'success') {
          alert('文件上传成功！');
          this.loadKnowledgeFiles();
          this.loadStats();
        } else {
          alert('上传失败: ' + (response.data.message || '未知错误'));
        }
      } catch (error) {
        console.error('上传失败:', error);
        alert('上传失败: ' + (error.message || '未知错误'));
      }
    },
    handleDragOver(event) {
      event.preventDefault();
      this.dragOver = true;
    },
    handleDragLeave() {
      this.dragOver = false;
    },
    handleDrop(event) {
      event.preventDefault();
      this.dragOver = false;
      
      const files = Array.from(event.dataTransfer.files);
      this.uploadFiles(files);
    },
    setActiveFilter(filter) {
      this.activeFilter = filter;
    },
    async deleteFile(fileId) {
      if (!confirm('确定要删除这个文件吗？')) {
        return;
      }
      
      try {
        const response = await api.deleteKnowledgeFile(fileId);
        if (response.data.status === 'success') {
          this.knowledgeFiles = this.knowledgeFiles.filter(file => file.id !== fileId);
          this.loadStats();
        } else {
          alert(response.data.message || '删除失败');
        }
      } catch (error) {
        console.error('删除文件失败:', error);
        alert('删除失败: ' + error.message);
      }
    },
    formatFileSize(bytes) {
      if (!bytes) return '0 B';
      const units = ['B', 'KB', 'MB', 'GB'];
      let size = bytes;
      let unitIndex = 0;

      while (size >= 1024 && unitIndex < units.length - 1) {
        size /= 1024;
        unitIndex++;
      }

      return `${size.toFixed(2)} ${units[unitIndex]}`;
    },
    formatDate(dateString) {
      if (!dateString) return 'N/A';
      const date = new Date(dateString);
      return date.toLocaleString('zh-CN');
    }
  }
};
</script>

<style scoped>
.knowledge-base {
  padding: 20px;
  background-color: #f5f7fa;
  min-height: 100vh;
}

h1 {
  text-align: center;
  color: #2563eb;
  margin-bottom: 20px;
}

.dashboard {
  margin-bottom: 30px;
}

.stats {
  display: flex;
  gap: 20px;
  margin-bottom: 20px;
}

.stat-item {
  background-color: white;
  border-radius: 8px;
  padding: 15px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  text-align: center;
  flex: 1;
  display: flex;
  align-items: center;
  gap: 15px;
}

.stat-icon {
  font-size: 24px;
}

.stat-info {
  text-align: left;
}

.stat-value {
  font-size: 24px;
  font-weight: bold;
  color: #2563eb;
  margin: 0 0 5px 0;
}

.stat-label {
  color: #6c757d;
  margin: 0;
}

.knowledge-management {
  background-color: white;
  border-radius: 8px;
  padding: 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.upload-section h3 {
  margin-top: 0;
  margin-bottom: 15px;
  color: #333;
}

.upload-area {
  border: 2px dashed #ccc;
  border-radius: 8px;
  padding: 40px;
  text-align: center;
  cursor: pointer;
  transition: border-color 0.3s;
}

.upload-area:hover {
  border-color: #2563eb;
}

.upload-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
}

.upload-icon {
  font-size: 48px;
}

.upload-hint {
  color: #6c757d;
  margin: 5px 0;
}

.upload-btn {
  background-color: #2563eb;
  color: white;
  border: none;
  padding: 10px 20px;
  border-radius: 4px;
  cursor: pointer;
  margin-top: 10px;
}

.upload-btn:hover {
  background-color: #1d4ed8;
}

.file-filters {
  margin: 20px 0;
  display: flex;
  gap: 10px;
}

.filter-btn {
  padding: 5px 15px;
  border: 1px solid #ddd;
  background-color: #f8f9fa;
  border-radius: 4px;
  cursor: pointer;
}

.filter-btn.active {
  background-color: #2563eb;
  color: white;
  border-color: #2563eb;
}

.file-table {
  width: 100%;
  border-collapse: collapse;
}

.file-table th,
.file-table td {
  border: 1px solid #ddd;
  padding: 10px;
  text-align: left;
}

.file-table th {
  background-color: #f8f9fa;
}

.status {
  padding: 4px 8px;
  border-radius: 4px;
  font-size: 0.8em;
}

.status.processed {
  background-color: #d4edda;
  color: #155724;
}

.status.uploaded {
  background-color: #fff3cd;
  color: #856404;
}

.status.processing {
  background-color: #cce5ff;
  color: #004085;
}

.action-btn {
  padding: 5px 10px;
  border: none;
  border-radius: 4px;
  cursor: pointer;
}

.action-btn.delete {
  background-color: #dc3545;
  color: white;
}

.empty-state {
  text-align: center;
  color: #999;
  padding: 40px 0;
}
</style>
