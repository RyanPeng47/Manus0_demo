# Manus Chat - 智能聊天应用

一个现代化的全栈智能聊天应用，集成 DeepSeek Reasoner 模型，提供精美的前端界面和强大的 AI 对话能力。

## ✨ 项目特点

- 🤖 **AI 驱动**：集成 DeepSeek Reasoner 模型，支持深度推理
- 🧠 **智能规划**：Planner 智能体自动分析查询，拆解复杂任务
- 🔧 **工具系统**：支持工具调用（当前：网络搜索）
- 🎨 **精美界面**：现代编辑风格设计，流畅的动画效果
- ⚡ **实时交互**：快速响应，优雅的用户体验
- 📱 **响应式设计**：完美适配桌面和移动设备
- 🔧 **易于扩展**：模块化设计，易于添加新工具

## 📁 项目结构

```
openmanus/
├── frontend/              # 前端代码
│   ├── index.html        # 主页面
│   ├── style.css         # 样式文件
│   └── script.js         # 交互逻辑
├── backend/              # 后端代码
│   ├── main.py           # FastAPI 应用（Planner-Executor 模式）
│   ├── tools.py          # 工具定义和执行（维护工具列表）
│   ├── prompts.py        # 提示词管理（Planner 和 Executor）
│   ├── config.py         # 配置管理
│   ├── .env              # 环境变量配置
│   ├── .env.example      # 环境变量示例
│   ├── requirements.txt  # Python 依赖
│   ├── README.md         # 后端使用文档
│   └── ARCHITECTURE.md   # 架构设计文档
└── README.md             # 项目说明（本文件）
```

## 🚀 快速启动

### 前置要求

- Python 3.8 或更高版本
- DeepSeek API Key（从 [DeepSeek 平台](https://platform.deepseek.com/api_keys) 获取）

### 步骤 1: 配置 DeepSeek API Key

编辑 `backend/.env` 文件，填入你的 API Key：

```env
DEEPSEEK_API_KEY=sk-your-actual-api-key-here
DEEPSEEK_MODEL=deepseek-reasoner
DEEPSEEK_MAX_TOKENS=4096
```

### 步骤 2: 安装依赖并启动后端

```bash
# 进入后端目录
cd backend

# 安装依赖
pip install -r requirements.txt

# 启动服务
python main.py
```

成功启动后，你会看到：
```
================================================================================
🚀 启动 Manus Chat 后端服务（集成 DeepSeek Reasoner）
================================================================================
📍 API地址: http://localhost:8000
📚 API文档: http://localhost:8000/docs
🤖 AI模型: deepseek-reasoner
🔑 API Key: 已配置 ✓
================================================================================
```

### 步骤 3: 打开前端页面

直接用浏览器打开 `frontend/index.html` 文件即可。

或者使用简单的 HTTP 服务器：

```bash
cd frontend
python -m http.server 8080
```

然后在浏览器中访问 `http://localhost:8080`

## 💬 使用方法

1. 确保后端服务正在运行
2. 在前端页面的输入框中输入消息
3. 点击"发送"按钮或按 Enter 键
4. 你的消息将显示在右侧
5. DeepSeek AI 的回复将显示在左侧
6. 后端控制台会打印详细的交互日志

## ✨ 功能特性

### 前端功能
- 💬 实时聊天界面
- 🎨 现代编辑风格设计（Crimson Pro + DM Sans 字体）
- 📱 响应式布局，完美适配各种设备
- ⌨️ 快捷键支持（Enter 发送，Shift+Enter 换行）
- ✨ 精致的动画效果和微交互
- 📍 消息时间戳显示
- 🎭 优雅的加载状态和错误提示

### 后端功能
- 🤖 集成 DeepSeek Reasoner 模型
- 🧠 **Planner 智能体**：自动分析查询，制定任务计划
- 🔧 **工具系统**：支持外部工具调用（网络搜索等）
- 💬 **Executor 智能体**：整合结果，生成高质量回复
- 📥 接收前端消息
- 🖨️ 控制台详细日志（方便调试）
- 📤 返回 AI 生成的内容、推理过程和任务规划
- 🔄 CORS 跨域支持
- 📚 自动生成 API 文档
- ⚠️ 完整的错误处理机制

## 🛠️ 技术栈

### 前端
- **HTML5** - 语义化结构
- **CSS3** - 现代样式（CSS Variables、Flexbox、Animations）
- **JavaScript** - ES6+ 原生实现
- **Google Fonts** - Crimson Pro（衬线）、DM Sans（无衬线）

### 后端
- **Python 3.8+** - 编程语言
- **FastAPI** - 高性能 Web 框架
- **Uvicorn** - ASGI 服务器
- **OpenAI SDK** - DeepSeek API 调用（兼容 OpenAI 接口）
- **Pydantic** - 数据验证
- **python-dotenv** - 环境变量管理

### AI 模型
- **DeepSeek Reasoner (V3.2)** - 支持深度推理的 AI 模型

## 📖 API 文档

后端服务启动后，访问以下地址查看自动生成的 API 文档：
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🏗️ 系统架构

本系统采用 **Planner-Executor** 模式，实现智能任务规划和执行：

```
用户消息 → Planner 智能体 → 工具执行 → Executor 智能体 → 返回结果
```

### 核心组件

#### 1. Planner 智能体
- **文件位置**：[backend/prompts.py](backend/prompts.py) (`PLANNER_SYSTEM_PROMPT`)
- **作用**：分析用户查询，判断是否需要工具，拆分复杂任务
- **输出**：JSON 格式的任务规划
- **模型**：使用 `deepseek-chat`（快速规划）

**规划示例：**
```json
{
  "分析": "用户想要了解 Vue 和 React 两个前端框架的区别",
  "子任务": [
    {
      "序号": 1,
      "任务描述": "搜索 Vue 框架的特点、优势和应用场景",
      "需要工具": "web_search",
      "工具参数": {
        "query": "Vue.js 框架特点优势 2025"
      }
    },
    {
      "序号": 2,
      "任务描述": "搜索 React 框架的特点、优势和应用场景",
      "需要工具": "web_search",
      "工具参数": {
        "query": "React 框架特点优势 2025"
      }
    },
    {
      "序号": 3,
      "任务描述": "综合对比 Vue 和 React 的异同",
      "需要工具": "none",
      "工具参数": {}
    }
  ]
}
```

#### 2. 工具系统
- **文件位置**：[backend/tools.py](backend/tools.py)
- **当前工具**：
  - `web_search` - 网络搜索工具
    - 参数：`query`（搜索关键词）、`max_results`（结果数量）
    - 用途：获取实时信息、最新资讯

**添加新工具步骤：**
1. 在 `tools.py` 的 `TOOLS` 列表中添加工具定义
2. 实现工具执行函数
3. 在 `execute_tool()` 中添加分发逻辑
4. 更新 Planner 提示词说明新工具用途

#### 3. Executor 智能体
- **文件位置**：[backend/prompts.py](backend/prompts.py) (`EXECUTOR_SYSTEM_PROMPT`)
- **作用**：基于规划和工具结果生成最终回复
- **模型**：使用 `deepseek-reasoner`（深度推理）

### 执行流程

1. **接收消息** → 用户消息到达后端
2. **Planner 分析** → 判断需求，制定计划
3. **工具执行**（可选）→ 调用搜索等外部工具
4. **Executor 生成** → 整合所有信息，生成回复
5. **返回结果** → 发送给前端显示

详细架构说明请查看：[backend/ARCHITECTURE.md](backend/ARCHITECTURE.md)

## 🖨️ 控制台输出示例

当用户发送消息时，后端控制台会显示详细的处理流程：

### 示例 1：对比分析（多个子任务）

**用户输入：** "分析 Vue 和 React 的区别"

```
================================================================================
[2025-02-01 14:30:25] 📥 收到用户消息:
内容: 分析 Vue 和 React 的区别
--------------------------------------------------------------------------------
🧠 Planner 正在分析任务...
✅ 任务规划完成:
  - 分析: 用户想要了解 Vue 和 React 两个前端框架的区别
  - 子任务数量: 3
  - 子任务 1: 搜索 Vue 框架的特点、优势和应用场景 [工具: web_search]
  - 子任务 2: 搜索 React 框架的特点、优势和应用场景 [工具: web_search]
  - 子任务 3: 综合对比 Vue 和 React 的异同
🔍 执行子任务 1: 搜索 'Vue.js 框架特点优势 2025'
  ✅ 搜索完成，找到 5 条结果
🔍 执行子任务 2: 搜索 'React 框架特点优势 2025'
  ✅ 搜索完成，找到 5 条结果
⏭️  子任务 3: 综合对比 Vue 和 React 的异同 (无需工具)
💬 Executor 正在生成回复...
✅ 回复生成完成
--------------------------------------------------------------------------------
🤖 最终回复:
推理过程: 基于搜索到的信息，分析两个框架的特点...
回复内容: # Vue vs React

## Vue 的特点
- 渐进式框架，易于上手
- 模板语法直观...
================================================================================
```

### 示例 2：单一查询（无需拆解）

**用户输入：** "什么是深度学习？"

```
================================================================================
[2025-02-01 14:35:12] 📥 收到用户消息:
内容: 什么是深度学习？
--------------------------------------------------------------------------------
🧠 Planner 正在分析任务...
✅ 任务规划完成:
  - 分析: 用户询问深度学习的基本概念，这是知识性问题
  - 子任务数量: 1
  - 子任务 1: 解释深度学习的定义、原理、应用场景和发展历程
⏭️  子任务 1: 解释深度学习的定义、原理、应用场景和发展历... (无需工具)
💬 Executor 正在生成回复...
✅ 回复生成完成
--------------------------------------------------------------------------------
🤖 最终回复:
推理过程: 从深度学习的定义开始，介绍其核心原理...
回复内容: 深度学习是机器学习的一个分支，它使用多层神经网络来学习数据的表示...
================================================================================
```

## 🐛 调试说明

### 查看后端日志
后端会在控制台打印详细的请求和响应信息，包括：
- 用户消息内容
- DeepSeek 模型的推理过程
- 最终回复内容
- 错误信息（如果有）

### 查看前端日志
打开浏览器的开发者工具（F12），在 Console 标签页可以查看：
- API 请求状态
- 错误信息
- 网络请求详情

## ⚙️ 配置说明

### DeepSeek API 配置

在 `backend/.env` 文件中配置：

| 环境变量 | 说明 | 默认值 |
|---------|------|--------|
| `DEEPSEEK_API_KEY` | API 密钥（必填） | - |
| `DEEPSEEK_MODEL` | 模型名称 | `deepseek-reasoner` |
| `DEEPSEEK_MAX_TOKENS` | 最大生成长度 | `4096` |

### 模型选择

- **deepseek-reasoner**: 推理模型，提供思维链（CoT），适合复杂问题
- **deepseek-chat**: 对话模型，快速响应，适合一般对话

## ❗ 常见问题

### 1. API Key 未配置

**问题**: 启动时报错 "未配置 DEEPSEEK_API_KEY"

**解决**:
1. 访问 https://platform.deepseek.com/api_keys 获取 API Key
2. 编辑 `backend/.env` 文件，填入真实的 API Key
3. 重启后端服务

### 2. 前端无法连接后端

**问题**: 发送消息时显示"发送消息失败"

**解决**:
1. 确认后端服务正在运行（端口 8000）
2. 检查浏览器控制台的错误信息
3. 确认 CORS 配置正确

### 3. 端口被占用

**问题**: 启动时提示端口 8000 已被占用

**解决**:
1. 修改 `backend/main.py` 中的端口号
2. 同时修改 `frontend/script.js` 中的 API 地址

### 4. DeepSeek API 调用失败

**问题**: 控制台显示 API 调用错误

**解决**:
1. 检查网络连接
2. 确认 API Key 是否正确
3. 查看 DeepSeek 账户配额
4. 检查 DeepSeek 服务状态

## 📝 下一步开发建议

- [ ] 添加消息历史记录存储（数据库）
- [ ] 实现多轮对话上下文管理
- [ ] 添加用户认证和会话管理
- [ ] 支持流式响应（实时显示 AI 输出）
- [ ] 添加消息编辑和删除功能
- [ ] 支持图片和文件上传
- [ ] 添加对话导出功能
- [ ] 实现打字指示器
- [ ] 添加主题切换（深色/浅色模式）
- [ ] 支持表情符号和 Markdown 渲染
- [ ] 添加语音输入功能
- [ ] 实现对话分享功能

## 📚 相关文档

### DeepSeek 相关
- [DeepSeek API 官方文档](https://api-docs.deepseek.com/)
- [Reasoning Model 指南](https://api-docs.deepseek.com/guides/reasoning_model)
- [Thinking Mode 指南](https://api-docs.deepseek.com/guides/thinking_mode)

### 框架文档
- [FastAPI 官方文档](https://fastapi.tiangolo.com/)
- [OpenAI Python SDK](https://github.com/openai/openai-python)

## 📄 许可证

MIT License

---

**Sources:**
- [Reasoning Model (deepseek-reasoner) | DeepSeek API Docs](https://api-docs.deepseek.com/guides/reasoning_model)
- [Your First API Call | DeepSeek API Docs](https://api-docs.deepseek.com/)
