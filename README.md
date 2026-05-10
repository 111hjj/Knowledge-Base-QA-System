# 🤖 AI知识库RAG工作流系统

[![License](https://img.shields.io/badge/License-AFL%20v3.0-blue.svg)](./LICENSE)
[![Python](https://img.shields.io/badge/Python-3.13+-green.svg)](https://www.python.org/)
[![Vue.js](https://img.shields.io/badge/Vue.js-3.x-4FC08D.svg)](https://vuejs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688.svg)](https://fastapi.tiangolo.com/)

## 📋 项目简介

本项目是一个基于 **RAG（Retrieval-Augmented Generation，检索增强生成）** 技术的企业级AI知识库管理系统。系统支持文档上传、智能检索、多模型对话等功能，可帮助企业快速构建私有知识库问答系统。

### ✨ 核心特性

- 🔍 **混合检索引擎**: 结合 FAISS 向量检索 + BM25 关键词检索，提升检索准确率
- 🤖 **多模型支持**: 支持 OpenAI GPT 系列、智谱AI GLM-4、DeepSeek 等主流大语言模型
- 📄 **智能文档处理**: 自动解析 PDF 文档，进行分块、向量化存储
- 💬 **对话管理系统**: 完整的对话历史记录、评分反馈机制
- 📊 **数据可视化**: 基于 ECharts 的统计面板，实时展示系统使用情况
- 🔒 **企业级架构**: 前后端分离，RESTful API 设计，支持横向扩展

## 📸 功能展示

### 💬 智能对话首页

系统启动后默认进入智能对话界面，AI 助手自动发送欢迎消息，用户可直接开始提问。

<p align="center">
  <img src="screenshots/chat-homepage.png" alt="智能对话首页" width="900">
</p>

**功能特点**：
- ✅ 顶部工具栏：新会话、清空当前、模型切换、历史记录
- ✅ AI 助手欢迎语引导用户提问
- ✅ 底部多行文本输入框，支持回车发送

---

### 💬 智能问答效果演示

用户提问后，系统基于知识库检索相关文档，生成结构化回答并展示参考资料来源。

<p align="center">
  <img src="screenshots/chat-answer-demo.png" alt="智能问答效果" width="900">
</p>

**展示内容**：
- 🤖 **AI 回答**：基于知识库内容的完整回答（RAG 技术介绍）
- 📎 **参考资料卡片**：可折叠展开，显示检索到的文档片段和来源文件名
- ⭐ **评分系统**：5 星评分 + 文字反馈输入框

---

### 📚 知识库文件管理

知识库管理页面展示所有已上传的文档，支持按状态筛选、搜索和删除操作。

<p align="center">
  <img src="screenshots/knowledge-base-files.png" alt="知识库文件管理" width="900">
</p>

**功能特点**：
- ✅ 文件列表展示（文件名、状态、上传时间、操作按钮）
- ✅ 状态标签显示（已处理 / 上传中 / 处理中）
- ✅ 全部状态筛选 + 关键词搜索
- ✅ 一键删除已上传文档
- ✅ 右上角「上传文件」快捷入口

---

### 📊 管理后台 - 仪表盘

仪表盘以卡片形式展示系统核心运行数据，一目了然掌握整体状况。

<p align="center">
  <img src="screenshots/admin-dashboard.png" alt="管理后台仪表盘" width="900">
</p>

**统计指标**：
| 指标 | 说明 |
|------|------|
| 知识库文件总数 | 已上传到系统的文档总数 |
| 待处理文件 | 正在排队等待处理的文档数 |
| 已处理文件 | 完成向量化入库的文档数 |
| 总提问数 | 用户累计发起的提问次数 |

左侧导航栏包含四大模块：**仪表盘** / **知识库管理** / **对话管理** / **系统设置**

---

### 💬 管理后台 - 对话记录管理

对话管理页面提供完整的对话历史查看、搜索和管理能力。

<p align="center">
  <img src="screenshots/admin-conversations.png" alt="对话记录管理" width="900">
</p>

**功能特点**：
- ✅ 完整对话列表（问题摘要、回答摘要、状态、创建时间、评分星级）
- ✅ 关键词搜索过滤对话记录
- ✅ 状态筛选（全部状态 / 已完成 / 处理中 / 失败）
- ✅ 评分可视化（1-5 星级直接展示）
- ✅ 支持批量重置操作

---

### ⚙️ 管理后台 - 系统设置

RAG 参数配置中心，可调整检索策略和文件类型支持。

<p align="center">
  <img src="screenshots/admin-settings.png" alt="系统设置" width="900">
</p>

**配置项说明**：

| 配置项 | 默认值 | 说明 |
|--------|--------|------|
| 检索文档数量 (Top K) | `4` | 返回给 LLM 的参考文档数量 |
| 相似度阈值 | `0.5` | 文档相关性过滤门槛 |
| 支持的文件类型 | TXT / PDF / DOCX / XLSX | 可上传的文档格式 |

点击「保存设置」即时生效，「重置」恢复默认值。

---

### 📁 截图目录

```
screenshots/
├── chat-homepage.png        # 智能对话首页（欢迎界面）
├── chat-answer-demo.png     # 智能问答完整效果（回答+参考资料+评分）
├── knowledge-base-files.png # 知识库文件管理（文件列表）
├── admin-dashboard.png      # 管理后台仪表盘
├── admin-conversations.png  # 对话记录管理
└── admin-settings.png       # 系统设置（RAG配置）
```

## 🏗️ 技术架构

```
┌─────────────────────────────────────────────────────────────┐
│                        前端 (Vue 3)                          │
│  ┌──────────┐  ┌──────────┐  ┌──────────────────────────┐   │
│  │ 聊天界面  │  │ 知识库管理 │  │      管理后台           │   │
│  └────┬─────┘  └────┬─────┘  └────────────┬─────────────┘   │
│       └──────────────┴─────────────────────┘                │
│                        │ API 调用                           │
├─────────────────────────────────────────────────────────────┤
│                      后端 (FastAPI)                         │
│  ┌────────────────────────────────────────────────────┐    │
│  │                   API 路由层                        │    │
│  └──────────────────────┬─────────────────────────────┘    │
│                         │                                   │
│  ┌──────────────────────▼─────────────────────────────┐    │
│  │                 RAG 核心协调器                       │    │
│  │  ┌─────────────┐  ┌─────────────┐  ┌────────────┐  │    │
│  │  │ 向量存储管理 │  │ LLM模型管理 │  │文档处理器  │  │    │
│  │  │   (FAISS)   │  │ (多模型支持) │  │ (PDF解析)  │  │    │
│  │  └─────────────┘  └─────────────┘  └────────────┘  │    │
│  └────────────────────────────────────────────────────┘    │
│                         │                                   │
│  ┌──────────────────────▼─────────────────────────────┐    │
│  │              数据层 (SQLAlchemy + MySQL)             │    │
│  └────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────┘
```

## 🛠️ 技术栈

### 后端
- **框架**: FastAPI 0.115 + Uvicorn
- **ORM**: SQLAlchemy 2.0
- **AI框架**: LangChain 0.2
- **向量数据库**: FAISS (CPU)
- **嵌入模型**: sentence-transformers
- **关键词检索**: rank-bm25
- **支持的LLM**:
  - OpenAI (GPT系列)
  - 智谱AI (GLM-4)
  - DeepSeek (deepseek-chat)

### 前端
- **框架**: Vue 3.3+
- **路由**: Vue Router 4.x
- **HTTP客户端**: Axios
- **图表库**: ECharts 5.x + Vue-ECharts
- **构建工具**: Vue CLI 5.x

### 数据库
- **关系型数据库**: MySQL (推荐) / SQLite (开发环境)
- **向量存储**: FAISS 本地索引

## 📦 项目结构

```
rag-work-flow-master/
├── backend/                    # 后端服务
│   ├── app/
│   │   ├── __init__.py        # FastAPI应用入口
│   │   ├── database.py         # 数据库配置
│   │   ├── api/
│   │   │   └── routes.py       # API路由定义
│   │   ├── ai_core/            # AI核心模块
│   │   │   ├── rag_core.py     # RAG核心协调器
│   │   │   ├── llm_manager.py  # 大语言模型管理器
│   │   │   ├── vector_store_manager.py  # 向量存储管理
│   │   │   └── document_processors/     # 文档处理器
│   │   │       └── document_processor.py
│   │   └── models/             # 数据模型
│   │       ├── conversation.py # 对话记录模型
│   │       └── knowledge_file.py # 知识库文件模型
│   ├── migrations/             # 数据库迁移脚本 (Alembic)
│   ├── requirements.txt        # Python依赖
│   ├── .env                    # 环境变量配置
│   └── run.py                  # 启动脚本
│
├── frontend/                   # 前端应用
│   ├── src/
│   │   ├── main.js            # 应用入口
│   │   ├── App.vue            # 根组件
│   │   ├── api/               # API接口封装
│   │   ├── router/            # 路由配置
│   │   ├── views/             # 页面视图
│   │   │   ├── ChatView.vue          # 聊天界面
│   │   │   ├── KnowledgeBaseView.vue # 知识库管理
│   │   │   └── AdminView.vue         # 管理后台
│   │   └── assets/            # 静态资源
│   ├── package.json           # Node.js依赖
│   └── vue.config.js          # Vue CLI配置
│
├── .gitignore
├── LICENSE                    # AFL v3.0 许可证
└── README.md                  # 项目说明文档
```

## 🚀 快速开始

### 环境要求

- **Python**: 3.13+
- **Node.js**: 16.x+
- **MySQL**: 8.0+ (或 SQLite 用于开发)
- **操作系统**: Windows/Linux/macOS

### 1️⃣ 克隆项目

```bash
git clone <repository-url>
cd rag-work-flow-master
```

### 2️⃣ 后端配置与启动

#### 安装Python依赖

```bash
cd backend
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple/
```

#### 配置环境变量

编辑 `backend/.env` 文件：

```env
# 应用配置
FLASK_ENV=development
SECRET_KEY=your-super-secret-key-change-in-production

# 数据库配置 (MySQL)
DATABASE_URL=mysql+pymysql://root:your_password@127.0.0.1:3306/ai_knowledge_base?charset=utf8mb4

# 或者使用SQLite (开发环境)
# DATABASE_URL=sqlite:///./app.db

# API密钥配置 (至少配置一个)
OPENAI_API_KEY=sk-your-openai-key
ZHIPUAI_API_KEY=your-zhipuai-key
DEEPSEEK_API_KEY=your-deepseek-key

# 存储路径配置
VECTOR_STORE_PATH=./faiss_index
UPLOAD_FOLDER=./uploads
```

#### 初始化数据库

```bash
# 使用Alembic执行数据库迁移
cd backend/migrations
alembic upgrade head
```

#### 启动后端服务

```bash
cd backend
python run.py
```

后端服务将在 `http://localhost:5000` 启动

### 3️⃣ 前端配置与启动

#### 安装Node.js依赖

```bash
cd frontend
npm install
```

#### 配置API代理（可选）

编辑 `frontend/vue.config.js`：

```javascript
module.exports = {
  devServer: {
    port: 8080,
    proxy: {
      '/api': {
        target: 'http://localhost:5000',
        changeOrigin: true
      }
    }
  }
}
```

#### 启动前端开发服务器

```bash
npm run serve
```

前端应用将在 `http://localhost:8080` 启动

### 4️⃣ 访问系统

打开浏览器访问：**http://localhost:8080**

## 📖 功能说明

### 1. 智能对话 (ChatView)

- **多模型切换**: 支持 OpenAI、智谱AI、DeepSeek 三种模型
- **流式输出**: 实时显示AI生成过程
- **上下文记忆**: 保持会话连贯性
- **来源追溯**: 显示参考的知识库文档片段
- **评分反馈**: 用户可对回答质量进行1-5星评分和文字反馈

**使用流程**:
1. 选择AI模型（默认为智谱AI）
2. 在输入框提问
3. 查看AI回答及参考资料
4. 对回答质量进行评分和反馈

### 2. 知识库管理 (KnowledgeBaseView)

- **文档上传**: 支持 PDF 格式文档批量上传
- **自动处理**: 文档自动解析、分块、向量化
- **文件管理**: 查看、删除已上传的文档
- **状态追踪**: 实时显示文档处理状态（上传中/已处理）

**支持的文档格式**:
- PDF (.pdf)

**处理流程**:
1. 上传 PDF 文档
2. 系统自动提取文本内容
3. 文本分块（chunking）
4. 生成向量 embeddings
5. 存入 FAISS 向量数据库
6. 更新 BM25 关键词索引

### 3. 管理后台 (AdminView)

- **数据统计面板**:
  - 总文件数 / 已处理文件数
  - 总对话数 / 完成对话数
  - 今日新增统计
- **对话记录管理**:
  - 分页浏览所有对话
  - 搜索历史对话（关键词搜索）
  - 删除对话记录
- **RAG参数配置**:
  - 检索数量 k (返回的相关文档数)
  - 相似度阈值 threshold

## 🔌 API 接口文档

### 基础接口

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/hello` | 测试接口 |
| GET | `/api/health-check` | 健康检查 |
| GET | `/api/test-db` | 数据库连接测试 |

### 知识库管理

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/upload` | 上传文档到知识库 |
| GET | `/api/knowledge-files` | 获取文件列表（分页） |
| DELETE | `/api/knowledge-files/{file_id}` | 删除指定文件 |

**上传文档示例**:

```bash
curl -X POST "http://localhost:5000/api/upload" \
  -H "Content-Type: multipart/form-data" \
  -F "files=@document1.pdf" \
  -F "files=@document2.pdf"
```

### 智能问答

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/ask` | 提问（基于知识库回答） |

**请求参数**:
- `question`: 问题内容 (必填)
- `model_type`: 模型类型 (`openai`/`zhipuai`/`deepseek`)，默认 `openai`
- `api_key`: API密钥 (可选，优先使用环境变量中的配置)

**示例请求**:

```json
POST /api/ask
{
  "question": "什么是RAG技术？",
  "model_type": "zhipuai"
}
```

**响应示例**:

```json
{
  "status": "success",
  "answer": "RAG（Retrieval-Augmented Generation）是一种结合了检索和生成的AI技术...",
  "source_documents": [
    "{\"content\": \"RAG技术的核心思想是...\", \"metadata\": {...}, \"index\": 1}"
  ],
  "conversation_id": 123
}
```

### 对话管理

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/conversations` | 获取对话列表（分页） |
| DELETE | `/api/conversations/{id}` | 删除对话记录 |
| POST | `/api/conversations/{id}/rate` | 评分 (rating: 1-5) |
| POST | `/api/conversations/{id}/feedback` | 文字反馈 |
| GET | `/api/conversations/search?query=` | 关键词搜索对话 |

### 统计与配置

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/stats` | 获取统计数据 |
| GET | `/api/rag-config` | 获取RAG配置 |
| POST | `/api/rag-config` | 保存RAG配置 |

## ⚙️ 高级配置

### RAG 参数调优

在管理后台或通过API调整以下参数：

- **k (检索数量)**: 控制返回的相关文档数量，默认值为 4
  - 增大 k 值可提供更多上下文，但可能引入噪声
  - 减小 k 值提高精确度，但可能遗漏相关信息

- **threshold (相似度阈值)**: 控制文档相关性过滤，默认值为 0.5
  - 提高阈值只保留高度相关的文档
  - 降低阈值允许更多文档参与生成

### 混合检索策略

系统采用**混合检索**策略，结合两种算法：

1. **FAISS 向量检索**: 基于语义相似度的深度学习匹配
2. **BM25 关键词检索**: 基于词频统计的传统信息检索

通过 `alpha` 参数控制两者权重：
- `alpha = 1.0`: 纯向量检索
- `alpha = 0.0`: 纯关键词检索
- `alpha = 0.5`: 均衡混合（推荐）

### 自定义嵌入模型

当前使用 `sentence-transformers` 默认模型。如需更换：

编辑 [vector_store_manager.py](backend/app/ai_core/vector_store_manager.py):

```python
# 默认模型: all-MiniLM-L6-v2
# 可选替代方案:
# - paraphrase-multilingual-MiniLM-L12-v2 (多语言)
# - all-mpnet-base-v2 (英文优化)
self.embeddings = HuggingFaceEmbeddings(model_name="your-model-name")
```

## 🎯 使用场景

- **企业知识库**: 构建内部文档问答系统，提升员工查询效率
- **技术文档助手**: 为产品文档、API文档提供智能问答
- **教育培训**: 基于教材、课件构建智能答疑系统
- **客户支持**: 整合FAQ、工单记录，自动化客服响应
- **法律合规**: 检索法规条文、合同条款，辅助决策

## 🔧 开发指南

### 添加新的LLM模型

1. 在 [llm_manager.py](backend/app/ai_core/llm_manager.py) 创建新模型类
2. 继承 `BaseChatModel` 并实现 `_generate` 方法
3. 在 `LLMManager.models` 字典注册新模型
4. 在前端 ChatView.vue 的模型选择器添加选项

### 扩展文档格式支持

1. 在 [document_processor.py](backend/app/ai_core/document_processors/document_processor.py) 添加新格式的解析逻辑
2. 更新上传接口的文件类型验证
3. 前端添加对应的文件类型过滤

### 数据库迁移

```bash
# 创建新的迁移脚本
alembic revision --autogenerate -m "description"

# 执行迁移
alembic upgrade head

# 回滚迁移
alembic downgrade -1
```

## 🐛 常见问题

### Q1: 上传文档后无法回答问题？

**A:** 检查以下几点：
1. 确认文档已成功处理（状态应为 `processed` 且 `vector_stored=true`）
2. 确保 FAISS 索引目录存在且有读写权限
3. 查看后端日志确认向量化过程无报错

### Q2: 如何切换不同的AI模型？

**A:** 
- 前端：在聊天界面顶部的下拉菜单选择模型
- API调用：在 `/api/ask` 接口的 `model_type` 参数指定（`openai`/`zhipuai`/`deepseek`）

### Q3: 支持哪些文档格式？

**A:** 当前版本主要支持 PDF 格式。可通过扩展 `document_processors` 模块添加对 Word、TXT、Markdown 等格式的支持。

### Q4: 如何部署到生产环境？

**A:** 
1. 修改 `.env` 中的 `FLASK_ENV=production`
2. 更换强密钥 `SECRET_KEY`
3. 使用 Gunicorn/Uvicorn 生产服务器
4. 配置 Nginx 反向代理
5. 设置 HTTPS
6. 定期备份数据库和 FAISS 索引

### Q5: 内存占用过高怎么办？

**A:** FAISS 向量索引会占用较多内存：
1. 减少上传文档的数量和大小
2. 调整分块大小（chunk size）
3. 考虑使用 FAISS GPU 版本加速并减少内存压力
4. 对于大规模数据，考虑使用 Milvus/Pinecone 等云端向量数据库

## 📊 性能指标

基于本地测试环境的参考数据：

| 操作 | 响应时间 | 说明 |
|------|---------|------|
| 文档上传+处理 | 2-10s | 取决于文档大小和页数 |
| 单次问答 | 1-5s | 取决于模型和网络延迟 |
| 向量检索 | <100ms | 千级文档规模 |
| 对话列表查询 | <200ms | 万级记录以内 |

*注：实际性能受硬件配置、网络状况、模型选择等因素影响*

## 🤝 贡献指南

欢迎贡献代码！请遵循以下步骤：

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

### 代码规范

- Python 遵循 PEP 8 规范
- Vue 组件采用 Composition API
- API 接口遵循 RESTful 设计原则
- 提交信息使用 Conventional Commits 规范

## 📄 许可证

本项目采用 [Academic Free License v3.0](./LICENSE) 许可证。

## 🙏 致谢

- [LangChain](https://github.com/langchain-ai/langchain) - LLM应用开发框架
- [FAISS](https://github.com/facebookresearch/faiss) - 高效向量相似度搜索
- [FastAPI](https://github.com/tiangolo/fastapi) - 现代化Python Web框架
- [Vue.js](https://github.com/vuejs/core) - 渐进式JavaScript框架
- [ECharts](https://github.com/apache/echarts) - 强大的数据可视化库
- [sentence-transformers](https://github.com/UKPLab/sentence-transformers) - 最先进的嵌入模型

---

<p align="center">
  Made with ❤️ by RAG Workflow Team
</p>

<p align="center">
  <b>如有问题或建议，欢迎提交 Issue 或 Pull Request</b>
</p>
