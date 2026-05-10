<template>
  <div id="app" :class="themeClass">
    <header class="header">
      <div class="logo">AI知识库系统</div>
      <nav class="nav">
        <router-link to="/chat">对话</router-link>
        <router-link to="/admin">管理</router-link>
      </nav>
    </header>

    <div v-if="appNotification.visible" :class="['app-notice', appNotification.type]">
      {{ appNotification.message }}
    </div>

    <main class="main-content">
      <router-view v-slot="{ Component }">
        <keep-alive :include="['ChatView']">
          <component :is="Component" />
        </keep-alive>
      </router-view>
    </main>

    <footer class="footer">
      <p>© 2026 AI知识库系统</p>
    </footer>
  </div>
</template>

<script>
export default {
  name: 'App',
  data() {
    return {
      appNotification: { visible: false, message: '', type: 'success' },
      theme: 'light'
    };
  },
  computed: {
    themeClass() {
      return this.theme;
    }
  },
  mounted() {
    localStorage.removeItem('theme');
    this.theme = 'light';

    window.addEventListener('app-notify', (e) => {
      const detail = e.detail || {};
      this.appNotification = {
        visible: true,
        message: detail.message,
        type: detail.type || 'success'
      };
      const duration = detail.duration || 3000;
      setTimeout(() => {
        this.appNotification.visible = false;
      }, duration);
    });

    window.addEventListener('theme-change', (e) => {
      const newTheme = e.detail.theme;
      this.theme = newTheme;
      localStorage.setItem('theme', newTheme);
    });
  }
};
</script>

<style>
:root {
  --primary-color: #3182ce;
  --secondary-color: #2d3748;
  --accent-color: #38a169;
}

#app {
  --global-header-height: 64px;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  color: var(--secondary-color);
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  padding-top: var(--global-header-height);
  margin: 0;
  padding-left: 0;
  padding-right: 0;
  background-color: white;
}

body {
  margin: 0;
  padding: 0;
  overflow-x: hidden;
}

.nav {
  display: flex !important;
  gap: 1rem;
  align-items: center;
}

.nav a {
  color: white !important;
  text-decoration: none;
  padding: 0.5rem 1rem;
  border-radius: 20px;
  transition: all 0.2s ease;
  white-space: nowrap;
  font-weight: 500;
}

.nav a:hover {
  background-color: rgba(255, 255, 255, 0.15);
  transform: translateY(-1px);
}

.nav a.router-link-exact-active {
  background-color: rgba(255, 255, 255, 0.25) !important;
}

.header {
  background-color: var(--secondary-color);
  color: white;
  height: var(--global-header-height);
  padding: 0 2rem;
  display: flex;
  justify-content: space-between;
  align-items: center;
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 300;
  width: 100%;
  margin: 0;
}

.logo {
  font-size: 1.5rem;
  font-weight: bold;
  color: white;
}

.main-content {
  flex: 1;
  padding: 0;
  margin-top: 0;
  width: 100%;
  box-sizing: border-box;
  background-color: white;
}

.footer {
  text-align: center;
  padding: 1rem;
  background-color: white;
  color: var(--secondary-color);
  margin-top: auto;
  border-top: 1px solid rgba(0, 0, 0, 0.1);
}

#app.dark {
  background-color: var(--secondary-color);
  color: white;
}

#app.dark .header {
  background-color: var(--secondary-color);
}

#app.dark .nav a {
  color: white;
}

#app.dark .nav a:hover {
  background-color: rgba(255, 255, 255, 0.15);
}

#app.dark .nav a.router-link-exact-active {
  background-color: rgba(49, 130, 206, 0.3) !important;
}

#app.dark .footer {
  background-color: var(--secondary-color);
  color: white;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
}

#app.dark .main-content {
  background-color: var(--secondary-color);
}

#app.dark .app-notice {
  background-color: rgba(0, 0, 0, 0.8);
  color: white;
}

#app.dark .app-notice.success {
  background-color: var(--accent-color);
}

#app.dark .app-notice.error {
  background-color: var(--primary-color);
}

#app.dark .app-notice.warning {
  background-color: var(--primary-color);
  color: white;
}

#app.dark .sidebar {
  background-color: var(--secondary-color);
  color: white;
}

#app.dark .nav-list li {
  color: white;
}

#app.dark .nav-list li:hover {
  background-color: rgba(255, 255, 255, 0.15);
  color: var(--primary-color);
}

#app.dark .nav-list li.active {
  background-color: rgba(49, 130, 206, 0.2);
  color: var(--primary-color);
}

#app.dark .stat-card {
  background-color: var(--secondary-color);
  border: 1px solid rgba(255, 255, 255, 0.1);
}

#app.dark .stat-value {
  color: white;
}

#app.dark .stat-label {
  color: white;
}

#app.dark .table-container {
  background-color: var(--secondary-color);
  border: 1px solid rgba(255, 255, 255, 0.1);
}

#app.dark .table-title {
  color: white;
}

#app.dark .data-table th {
  background-color: var(--secondary-color);
  color: white;
  border-bottom-color: rgba(255, 255, 255, 0.1);
}

#app.dark .data-table td {
  color: white;
  border-bottom-color: rgba(255, 255, 255, 0.1);
}

#app.dark .data-table tr:hover {
  background-color: rgba(255, 255, 255, 0.05);
}

#app.dark .empty-state {
  color: white;
}

#app.dark .chart-card {
  background-color: var(--secondary-color);
  border: 1px solid rgba(255, 255, 255, 0.1);
}

#app.dark .chart-title {
  color: white;
}

#app.dark .chart-container {
  background-color: var(--secondary-color);
}

#app.dark .settings-container {
  background-color: var(--secondary-color);
  border: 1px solid rgba(255, 255, 255, 0.1);
}

#app.dark .setting-card {
  background-color: var(--secondary-color);
  border-color: rgba(255, 255, 255, 0.1);
}

#app.dark .setting-title {
  color: white;
  border-bottom-color: rgba(255, 255, 255, 0.1);
}

#app.dark .setting-item label {
  color: white;
}

#app.dark .setting-item input,
#app.dark .setting-item select {
  background-color: var(--secondary-color);
  border-color: rgba(255, 255, 255, 0.2);
  color: white;
}

#app.dark .setting-item input:focus,
#app.dark .setting-item select:focus {
  border-color: var(--primary-color);
  box-shadow: 0 0 0 2px rgba(49, 130, 206, 0.3);
}

#app.dark .file-type-item {
  background-color: var(--secondary-color);
  border-color: rgba(255, 255, 255, 0.2);
  color: white;
}

#app.dark .file-type-item:hover {
  background-color: var(--secondary-color);
  border-color: var(--primary-color);
}

#app.dark .search-bar input,
#app.dark .search-type-select {
  background-color: var(--secondary-color);
  border-color: rgba(255, 255, 255, 0.2);
  color: white;
}

#app.dark .search-bar input:focus,
#app.dark .search-type-select:focus {
  border-color: var(--primary-color);
  box-shadow: 0 0 0 2px rgba(49, 130, 206, 0.3);
}

#app.dark .search-btn {
  background-color: var(--primary-color);
}

#app.dark .reset-btn {
  background-color: var(--secondary-color);
  color: white;
  border-color: rgba(255, 255, 255, 0.2);
}

#app.dark .reset-btn:hover {
  background-color: var(--secondary-color);
  border-color: var(--primary-color);
}

#app.dark .save-btn {
  background-color: var(--accent-color);
}

#app.dark .delete-btn {
  background-color: var(--primary-color);
}

#app.dark .upload-btn {
  background-color: var(--primary-color);
}

#app.dark .status {
  color: white;
}

#app.dark .status.processed,
#app.dark .status.completed {
  background-color: rgba(49, 130, 206, 0.2);
  color: var(--primary-color);
}

#app.dark .status.processing,
#app.dark .status.pending {
  background-color: rgba(49, 130, 206, 0.2);
  color: var(--primary-color);
}

#app.dark .status.failed {
  background-color: rgba(49, 130, 206, 0.2);
  color: var(--primary-color);
}
</style>
