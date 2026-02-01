# Manus Chat 后端服务（集成 DeepSeek Reasoner）

基于 FastAPI 和 DeepSeek Reasoner 模型构建的智能聊天后端服务。

## 🤖 功能特性

- ✅ 接收前端发送的消息
- ✅ 调用 DeepSeek Reasoner 模型生成 AI 回复
- ✅ 在控制台打印用户消息和模型回复（方便调试）
- ✅ 返回 AI 生成的内容给前端
- ✅ 支持 CORS 跨域请求
- ✅ 自动生成 API 文档
- ✅ 完整的错误处理机制

## 🚀 快速开始

### 1. 获取 DeepSeek API Key

访问 [DeepSeek 平台](https://platform.deepseek.com/api_keys) 注册并获取你的 API Key。

### 2. 配置 API Key

编辑 `backend/.env` 文件，填入你的 API Key：

```env
DEEPSEEK_API_KEY=your_actual_api_key_here
DEEPSEEK_MODEL=deepseek-reasoner
DEEPSEEK_MAX_TOKENS=4096
```

### 3. 安装依赖

```bash
cd backend
pip install -r requirements.txt
```

### 4. 启动服务

```bash
python main.py
```

服务启动后，你会看到：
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

## 📝 API 接口说明

### POST /api/chat

发送聊天消息并获取 AI 回复。

**请求体：**
```json
{
  "message": "什么是人工智能？"
}
```

**响应：**
```json
{
  "message": "人工智能（AI）是计算机科学的一个分支...",
  "reasoning": "首先，我需要解释人工智能的基本概念...",
  "timestamp": "14:30:25"
}
```

**字段说明：**
- `message`: AI 生成的最终回复内容
- `reasoning`: DeepSeek Reasoner 模型的推理过程（可选）
- `timestamp`: 消息时间戳

## 🖨️ 控制台输出示例

当收到消息并调用 DeepSeek 模型时，后端控制台会显示：

```
================================================================================
[2025-02-01 14:30:25] 📥 收到用户消息:
内容: 什么是人工智能？
--------------------------------------------------------------------------------
🤖 DeepSeek 模型回复:
推理过程: 首先，我需要解释人工智能的基本概念，包括它的定义、历史发展...
最终回复: 人工智能（AI）是计算机科学的一个分支，致力于创建能够执行通常需要人类智能的任务的系统...
================================================================================
```

## 🛠️ 技术栈

- **FastAPI**: 现代、快速的 Web 框架
- **Uvicorn**: ASGI 服务器
- **OpenAI SDK**: 用于调用 DeepSeek API（兼容 OpenAI 接口）
- **Pydantic**: 数据验证
- **python-dotenv**: 环境变量管理

## ⚙️ 配置说明

### 环境变量（.env 文件）

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| `DEEPSEEK_API_KEY` | DeepSeek API 密钥（必填） | - |
| `DEEPSEEK_MODEL` | 使用的模型名称 | `deepseek-reasoner` |
| `DEEPSEEK_MAX_TOKENS` | 最大生成 token 数 | `4096` |

### 模型说明

**deepseek-reasoner** 是 DeepSeek 的推理模型，具有以下特点：
- 生成链式推理过程（Chain of Thought）
- 提供推理过程和最终答案两部分内容
- 适合需要深度思考的复杂问题
- 最大支持 64K tokens

## 🧪 测试 API

### 方法 1：使用 API 文档（推荐）
打开浏览器访问：http://localhost:8000/docs

### 方法 2：使用 curl
```bash
curl -X POST "http://localhost:8000/api/chat" \
     -H "Content-Type: application/json" \
     -d "{\"message\":\"你好，请介绍一下自己\"}"
```

### 方法 3：使用 Python
```python
import requests

response = requests.post(
    "http://localhost:8000/api/chat",
    json={"message": "你好，请介绍一下自己"}
)

print(response.json())
```

## 🔧 开发说明

### 修改端口

编辑 `main.py` 文件的最后一行：

```python
uvicorn.run(app, host="0.0.0.0", port=8000)  # 修改 port 参数
```

如果修改了端口，记得同步修改前端的 API 地址（在 `frontend/script.js` 中）。

### 生产环境部署

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

## ❗ 故障排除

### 1. API Key 未配置错误

**错误信息：**
```
⚠️  未配置 DEEPSEEK_API_KEY!
请在 backend/.env 文件中设置你的 DeepSeek API Key
获取地址: https://platform.deepseek.com/api_keys
```

**解决方法：** 在 `.env` 文件中正确配置 API Key。

### 2. 端口被占用

如果 8000 端口被占用，修改为其他端口，同时更新前端配置。

### 3. CORS 错误

如果遇到跨域问题，检查 `main.py` 中的 CORS 配置。生产环境应指定具体的前端域名。

### 4. DeepSeek API 调用失败

- 检查网络连接
- 确认 API Key 是否正确
- 查看 API 配额是否用完
- 检查 DeepSeek 服务状态

## 📚 相关文档

- [DeepSeek API 官方文档](https://api-docs.deepseek.com/)
- [DeepSeek Reasoner 模型指南](https://api-docs.deepseek.com/guides/reasoning_model)
- [FastAPI 官方文档](https://fastapi.tiangolo.com/)
- [OpenAI Python SDK](https://github.com/openai/openai-python)

## 📄 许可证

MIT License
