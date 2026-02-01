# Manus Chat 后端架构说明

## 🏗️ 系统架构

本系统采用 **Planner-Executor** 模式，结合工具调用能力，实现智能任务规划和执行。

```
用户消息
   ↓
[Planner 智能体]  ← 分析查询，制定计划
   ↓
[任务执行器]      ← 调用工具（如搜索）
   ↓
[Executor 智能体] ← 整合结果，生成回复
   ↓
返回用户
```

## 📂 文件说明

### 核心模块

#### 1. **main.py** - 主应用入口
- FastAPI 应用定义
- API 路由处理
- Planner-Executor 流程编排
- 错误处理和日志输出

**关键函数：**
- `call_planner(user_message)` - 调用 Planner 分析任务
- `execute_tasks(plan)` - 执行工具调用
- `call_executor(user_message, plan, tool_results)` - 生成最终回复

#### 2. **tools.py** - 工具定义和执行
维护所有可供 AI 调用的工具。

**当前工具列表：**
- `web_search` - 网络搜索工具
  - 参数：`query`（搜索关键词）、`max_results`（结果数量）
  - 用途：获取实时信息、最新资讯

**工具格式：** 符合 OpenAI Function Calling 规范

```python
{
    "type": "function",
    "function": {
        "name": "web_search",
        "description": "搜索互联网获取最新信息...",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {...},
                "max_results": {...}
            }
        }
    }
}
```

**关键函数：**
- `get_tools()` - 获取所有工具定义
- `execute_tool(tool_name, **kwargs)` - 执行指定工具
- `execute_web_search(query, max_results)` - 搜索工具实现

#### 3. **prompts.py** - 提示词管理
维护所有智能体的系统提示词。

**Planner 提示词** (`PLANNER_SYSTEM_PROMPT`)
- 作用：指导 AI 分析用户查询，制定任务计划
- 输出格式：JSON 格式的任务规划
- 包含：
  - 任务分析流程
  - 工具使用指南
  - 输出格式规范
  - 大量示例

**Executor 提示词** (`EXECUTOR_SYSTEM_PROMPT`)
- 作用：指导 AI 基于规划和工具结果生成回复
- 包含：回答原则和质量要求

**关键函数：**
- `get_planner_prompt()` - 获取 Planner 提示词
- `get_executor_prompt()` - 获取 Executor 提示词

#### 4. **config.py** - 配置管理
- 加载环境变量
- 验证配置项
- 提供配置访问接口

#### 5. **.env** - 环境变量
- `DEEPSEEK_API_KEY` - API 密钥
- `DEEPSEEK_MODEL` - 使用的模型
- `DEEPSEEK_MAX_TOKENS` - 最大生成长度

## 🔄 执行流程详解

### 步骤 1: Planner 分析

当用户消息到达时：

```python
# 1. 调用 Planner
plan = call_planner(user_message)
```

Planner 会分析：
- 是否需要使用工具？
- 需要哪些工具？
- 如何拆分任务？
- 任务执行顺序？

输出示例：
```json
{
  "需要搜索": true,
  "原因": "用户询问实时天气信息",
  "子任务列表": [
    {
      "任务编号": 1,
      "任务描述": "搜索北京今天的天气",
      "需要工具": "web_search",
      "搜索关键词": "北京今天天气"
    }
  ],
  "执行策略": "先搜索再整理"
}
```

### 步骤 2: 工具执行

根据 Planner 的规划执行工具：

```python
# 2. 执行工具调用
if plan.get("需要搜索", False):
    tool_results = execute_tasks(plan)
```

对于每个需要工具的子任务：
- 提取工具名称和参数
- 调用对应的工具函数
- 收集执行结果

### 步骤 3: Executor 生成回复

将所有信息传递给 Executor：

```python
# 3. 生成最终回复
ai_message, reasoning = call_executor(
    user_message,
    plan,
    tool_results
)
```

Executor 会：
- 理解用户问题
- 分析任务规划
- 整合工具结果
- 生成连贯的回复

## 🎯 设计模式

### 1. Planner-Executor 模式

**优点：**
- **任务分解**：复杂查询自动拆分为子任务
- **工具选择**：智能判断是否需要外部工具
- **灵活扩展**：易于添加新工具
- **调试友好**：每个步骤可独立查看

**适用场景：**
- 需要多步推理的复杂问题
- 需要调用外部工具的场景
- 需要结构化任务管理

### 2. 双模型策略

- **Planner**: 使用 `deepseek-chat`（更快，适合规划）
- **Executor**: 使用 `deepseek-reasoner`（更强，适合推理）

### 3. 工具抽象

所有工具遵循统一接口：
```python
def execute_tool(tool_name: str, **kwargs) -> dict:
    # 工具执行逻辑
    return result
```

## 📊 控制台输出示例

```
================================================================================
[2025-02-01 14:30:25] 📥 收到用户消息:
内容: 今天北京天气怎么样？
--------------------------------------------------------------------------------
🧠 Planner 正在分析任务...
✅ 任务规划完成:
  - 需要搜索: True
  - 子任务数量: 2
🔍 执行任务 1: 搜索 '北京今天天气'
  ✅ 搜索完成，找到 5 条结果
⏭️ 任务 2: 整理并呈现天气信息 (无需工具)
💬 Executor 正在生成回复...
✅ 回复生成完成
--------------------------------------------------------------------------------
🤖 最终回复:
推理过程: 基于搜索结果，北京今天...
回复内容: 北京今天天气晴朗，气温 15-25℃...
================================================================================
```

## 🔧 扩展指南

### 添加新工具

1. 在 `tools.py` 中定义工具：
```python
TOOLS.append({
    "type": "function",
    "function": {
        "name": "your_tool_name",
        "description": "工具描述",
        "parameters": {...}
    }
})
```

2. 实现工具函数：
```python
def execute_your_tool(**kwargs):
    # 实现逻辑
    return result
```

3. 在 `execute_tool` 中添加分发：
```python
if tool_name == "your_tool_name":
    return execute_your_tool(**kwargs)
```

4. 更新 Planner 提示词，说明新工具的用途

### 修改提示词

直接编辑 `prompts.py` 中的提示词字符串：
- `PLANNER_SYSTEM_PROMPT` - Planner 行为
- `EXECUTOR_SYSTEM_PROMPT` - Executor 行为

## 🚀 性能优化建议

1. **缓存工具结果**：相同查询避免重复调用
2. **并行执行**：独立的工具调用可以并行
3. **结果压缩**：工具返回大量数据时进行摘要
4. **超时控制**：设置工具执行超时限制

## 📚 相关资源

- [OpenAI Function Calling 文档](https://platform.openai.com/docs/guides/function-calling)
- [DeepSeek API 文档](https://api-docs.deepseek.com/)
- [FastAPI 文档](https://fastapi.tiangolo.com/)
