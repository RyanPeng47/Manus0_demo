# 搜索工具文档

## 概述

本系统集成了真实的互联网搜索功能，支持多个搜索引擎，可以获取最新的实时信息。

## 支持的搜索引擎

### 1. DuckDuckGo（推荐）

**特点：**
- ✅ 完全免费，无需 API Key
- ✅ 隐私友好，不追踪用户
- ✅ 开箱即用，无需额外配置
- ⚠️ 有速率限制（正常使用不受影响）

**适用场景：**
- 开发和测试
- 个人项目
- 对隐私有要求的应用

### 2. Tavily（可选）

**特点：**
- ✅ 专为 AI 应用优化
- ✅ 提供更好的内容总结
- ✅ 返回 AI 生成的答案
- ✅ 更适合 RAG（检索增强生成）
- ❌ 需要 API Key（付费）

**适用场景：**
- 生产环境
- 需要高质量搜索结果的应用
- AI 研究和应用

**获取 API Key：** https://tavily.com

## 配置说明

### 基础配置（使用 DuckDuckGo）

在 `.env` 文件中：

```bash
SEARCH_ENGINE=duckduckgo
```

无需其他配置，直接可用！

### 使用 Tavily

1. 注册并获取 Tavily API Key：https://tavily.com

2. 在 `.env` 文件中配置：

```bash
SEARCH_ENGINE=tavily
TAVILY_API_KEY=your_tavily_api_key_here
```

## 搜索结果格式

### 成功响应

```json
{
  "success": true,
  "engine": "duckduckgo",
  "query": "Python programming",
  "results": [
    {
      "title": "Python 官方网站",
      "snippet": "Python 是一种易于学习、功能强大的编程语言...",
      "url": "https://www.python.org/"
    }
  ],
  "total_results": 5,
  "timestamp": "2025-02-01 14:30:25"
}
```

### Tavily 额外字段

使用 Tavily 时，还会返回：

```json
{
  "answer": "Python 是一种高级编程语言，以其简洁的语法和强大的库生态系统而闻名..."
}
```

### 错误响应

```json
{
  "success": false,
  "engine": "duckduckgo",
  "query": "test query",
  "error": "Ratelimit exceeded",
  "timestamp": "2025-02-01 14:30:25"
}
```

## 后端日志输出

现在后端日志已简化，**只打印工具执行结果**，格式如下：

```
================================================================================
🔍 [工具执行] 子任务 1: 搜索 Vue 框架的特点和优势
================================================================================
搜索引擎: duckduckgo
搜索关键词: Vue.js 框架特点优势 2025
--------------------------------------------------------------------------------
✅ 搜索成功 | 引擎: duckduckgo | 结果数: 5
--------------------------------------------------------------------------------

[结果 1]
标题: Vue.js - The Progressive JavaScript Framework
摘要: Vue is a JavaScript framework for building web user interfaces. It builds on top of standard HTML, CSS, and JavaScript...
链接: https://vuejs.org/

[结果 2]
标题: Vue.js Tutorial
摘要: Vue.js is a progressive framework for building user interfaces...
链接: https://www.w3schools.com/vue/

================================================================================
```

## 开发标准

本实现遵循以下开发标准：

### OpenAI Function Calling 格式

工具定义严格遵循 OpenAI 的 Function Calling 规范：

```python
{
    "type": "function",
    "function": {
        "name": "web_search",
        "description": "搜索互联网获取最新信息...",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "搜索关键词..."
                },
                "max_results": {
                    "type": "integer",
                    "description": "返回的最大搜索结果数量",
                    "default": 5
                }
            },
            "required": ["query"]
        }
    }
}
```

### 参考资源

- [OpenAI Function Calling](https://platform.openai.com/docs/guides/function-calling)
- [OpenAI Web Search Tool](https://platform.openai.com/docs/guides/tools-web-search)
- [Tavily API Documentation](https://docs.tavily.com/)
- [DuckDuckGo Search API](https://github.com/deedy5/duckduckgo_search)

## 使用示例

### 简单查询

**用户输入：** "今天北京天气怎么样？"

**Planner 规划：**
- 子任务 1: 搜索北京今天的天气

**工具执行：**
- 调用 `web_search("北京今天天气")`

**结果：** 返回最新的天气信息

### 对比分析

**用户输入：** "Vue 和 React 哪个更好？"

**Planner 规划：**
- 子任务 1: 搜索 Vue 框架特点
- 子任务 2: 搜索 React 框架特点
- 子任务 3: 综合对比分析

**工具执行：**
- 调用 `web_search("Vue.js 框架特点优势 2025")`
- 调用 `web_search("React 框架特点优势 2025")`

**结果：** Executor 基于搜索结果生成详细对比

## 常见问题

### Q: DuckDuckGo 提示 "Ratelimit" 错误？

**A:** 这是正常的速率限制保护。解决方案：
1. 等待几分钟后再试
2. 在实际使用中，用户不会频繁搜索，很少遇到此问题
3. 如需高频搜索，建议使用 Tavily

### Q: 如何添加新的搜索引擎？

**A:** 在 `tools.py` 中：
1. 添加新的搜索引擎实现函数（如 `execute_web_search_bing()`）
2. 在 `execute_web_search()` 中添加分支逻辑
3. 更新 `.env` 文件的 `SEARCH_ENGINE` 配置

### Q: 搜索结果如何传递给 Executor？

**A:** 流程如下：
1. Planner 分析查询，生成子任务
2. `execute_tasks()` 执行搜索工具
3. 搜索结果保存在 `tool_results` 列表中
4. `call_executor()` 接收 `tool_results` 作为上下文
5. Executor 基于搜索结果生成最终回复

## 性能优化

当前实现为**串行执行**多个搜索任务。未来可以优化为**并行执行**：

```python
import asyncio

async def execute_tasks_parallel(plan: dict):
    tasks = []
    for task in plan.get("子任务", []):
        if task.get("需要工具") == "web_search":
            tasks.append(asyncio.create_task(
                execute_web_search_async(...)
            ))

    results = await asyncio.gather(*tasks)
    return results
```

## 扩展建议

1. **添加更多搜索引擎**
   - Bing Search API
   - Google Custom Search
   - SearXNG（自托管）

2. **搜索结果缓存**
   - 使用 Redis 缓存常见查询
   - 避免重复搜索相同内容

3. **搜索结果过滤**
   - 过滤低质量内容
   - 去重相似结果

4. **搜索结果排序**
   - 按相关性排序
   - 按时间新鲜度排序

## 参考链接

- [OpenAI Agents SDK](https://github.com/openai/swarm)
- [Model Context Protocol (MCP)](https://modelcontextprotocol.io/)
- [OneSearch MCP Server](https://github.com/yokingma/one-search-mcp)
