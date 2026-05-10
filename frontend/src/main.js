import { createApp } from 'vue';
import App from './App.vue';
import router from './router';
import { api } from './api';

// 创建Vue应用实例
const app = createApp(App);

// 挂载API实例到全局属性，方便在组件中使用
app.config.globalProperties.$api = api;

// 使用路由器
app.use(router);

// 挂载应用
app.mount('#app');

// 全局样式
import './assets/css/style.css';

// 确保在创建Vue实例前正确配置环境变量
if (typeof process !== 'undefined' && process.env) {
    console.log('Environment variables:', process.env);
}

// 确保API服务已正确初始化
if (typeof api !== 'undefined') {
    console.log('API service initialized successfully');
} else {
    console.error('API service initialization failed');
}