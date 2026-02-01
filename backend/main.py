from datetime import datetime
import asyncio
import json
import os

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
import httpx
from openai import OpenAI
from pydantic import BaseModel

from config import Config
from prompts import get_executor_prompt, get_planner_prompt, get_verifier_prompt
from tools import execute_tool

app = FastAPI(title="Manus Chat API with DeepSeek + Planner")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境中应该指定具体的前端域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def _build_http_client() -> httpx.Client:
    proxy = os.getenv("DEEPSEEK_PROXY")
    if proxy:
        return httpx.Client(proxies=proxy, timeout=60.0)
    # 默认不信任系统代理，避免被 HTTP_PROXY 误伤
    return httpx.Client(timeout=60.0, trust_env=False)


client = OpenAI(
    api_key=Config.DEEPSEEK_API_KEY,
    base_url=Config.DEEPSEEK_BASE_URL,
    http_client=_build_http_client(),
)


class ChatMessage(BaseModel):
    message: str


class ChatResponse(BaseModel):
    message: str
    reasoning: str = ""
    plan: dict = {}
    timestamp: str


def call_planner(user_message: str) -> dict:
    """
    调用 Planner 智能体分析用户查询并拆解子任务
    """
    messages = [
        {"role": "system", "content": get_planner_prompt()},
        {"role": "user", "content": user_message},
    ]

    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=messages,
        max_tokens=2000,
    )

    planner_output = response.choices[0].message.content

    try:
        if "```json" in planner_output:
            json_start = planner_output.find("```json") + 7
            json_end = planner_output.find("```", json_start)
            json_str = planner_output[json_start:json_end].strip()
        elif "```" in planner_output:
            json_start = planner_output.find("```") + 3
            json_end = planner_output.find("```", json_start)
            json_str = planner_output[json_start:json_end].strip()
        else:
            json_str = planner_output

        return json.loads(json_str)
    except json.JSONDecodeError as exc:
        print(f"⚠️  [Planner] JSON 解析失败: {exc}")
        return {
            "分析": "规划解析失败，直接回答用户问题",
            "子任务": [
                {
                    "序号": 1,
                    "任务描述": "直接回答用户问题",
                    "需要工具": "none",
                    "工具参数": {},
                }
            ],
        }


def execute_tasks(plan: dict) -> list:
    """
    执行任务规划中的工具调用
    """
    results = []

    for task in plan.get("子任务", []):
        task_num = task.get("序号")
        task_desc = task.get("任务描述", "")
        tool_name = task.get("需要工具", "none")
        tool_params = task.get("工具参数", {})

        if tool_name == "web_search":
            query = tool_params.get("query", "")
            if query:
                print(f"\n{'='*80}")
                print(f"🔍 [工具执行] 子任务 {task_num}: {task_desc}")
                print(f"{'='*80}")
                print(f"搜索引擎: {os.getenv('SEARCH_ENGINE', 'duckduckgo')}")
                print(f"搜索关键词: {query}")
                print(f"{'-'*80}")

                result = execute_tool("web_search", query=query)
                results.append(
                    {
                        "序号": task_num,
                        "任务描述": task_desc,
                        "工具": tool_name,
                        "结果": result,
                    }
                )

                if result.get("success"):
                    print(
                        "✅ 搜索成功 | 引擎: "
                        f"{result.get('engine')} | 结果数: {result.get('total_results', 0)}"
                    )
                    print(f"{'-'*80}")
                    for idx, record in enumerate(result.get("results", []), 1):
                        print(f"\n[结果 {idx}]")
                        print(f"标题: {record.get('title', 'N/A')}")
                        print(f"摘要: {record.get('snippet', 'N/A')[:200]}...")
                        print(f"链接: {record.get('url', 'N/A')}")

                    if result.get("answer"):
                        print(f"\n{'-'*80}")
                        print(f"📝 Tavily AI 答案: {result.get('answer')}")
                else:
                    print(f"❌ 搜索失败: {result.get('error', 'Unknown error')}")

                print(f"{'='*80}\n")
            else:
                print(f"⚠️  子任务 {task_num} 缺少搜索关键词\n")
        elif tool_name == "none":
            pass
        else:
            print(f"⚠️  子任务 {task_num} 使用了未知工具: {tool_name}\n")

    return results


def call_executor(user_message: str, plan: dict, tool_results: list) -> tuple[str, str]:
    """
    调用 Executor 智能体生成最终回复
    """
    context = f"""
用户问题: {user_message}

任务规划:
{json.dumps(plan, ensure_ascii=False, indent=2)}
"""

    if tool_results:
        context += "\n工具执行结果:\n"
        for result in tool_results:
            context += f"\n子任务 {result['序号']}: {result['任务描述']}\n"
            context += f"结果: {json.dumps(result['结果'], ensure_ascii=False, indent=2)}\n"

    context += "\n请基于以上信息，回答用户的问题。"

    messages = [
        {"role": "system", "content": get_executor_prompt()},
        {"role": "user", "content": context},
    ]

    response = client.chat.completions.create(
        model=Config.DEEPSEEK_MODEL,
        messages=messages,
        max_tokens=Config.DEEPSEEK_MAX_TOKENS,
    )

    ai_message = response.choices[0].message.content
    reasoning_content = ""

    if hasattr(response.choices[0].message, "reasoning_content"):
        reasoning_content = response.choices[0].message.reasoning_content or ""

    return ai_message, reasoning_content


def call_verifier(
    user_message: str, plan: dict, tool_results: list, draft_response: str
) -> str:
    """
    调用 Verifier 智能体对回答进行校验和优化
    """
    context = f"""
用户原始问题: {user_message}

任务规划:
{json.dumps(plan, ensure_ascii=False, indent=2)}
"""

    if tool_results:
        context += "\n工具执行结果:\n"
        for result in tool_results:
            context += f"\n子任务 {result['序号']}: {result['任务描述']}\n"
            context += f"结果: {json.dumps(result['结果'], ensure_ascii=False, indent=2)}\n"

    context += f"\nExecutor 生成的草稿回答:\n{draft_response}\n"
    context += "\n请对上述草稿回答进行真实性、完整性校验和表达优化。"

    print(f"\n{'>'*30} Verifier 输入上下文 {'>'*30}")
    print(context)
    print(f"{'<'*30} Verifier 输入结束 {'<'*30}\n")

    messages = [
        {"role": "system", "content": get_verifier_prompt()},
        {"role": "user", "content": context},
    ]

    response = client.chat.completions.create(
        model=Config.DEEPSEEK_MODEL,
        messages=messages,
        max_tokens=Config.DEEPSEEK_MAX_TOKENS,
    )

    verified_message = response.choices[0].message.content

    print(f"\n{'='*30} Verifier 最终优化输出 {'='*30}")
    print(verified_message)
    print(f"{'='*80}\n")

    return verified_message


async def chat_stream_generator(user_message: str):
    """
    流式生成聊天响应，发送进度更新
    """
    try:
        yield (
            "data: "
            + json.dumps(
                {"type": "status", "message": "正在规划任务...", "stage": "planning"},
                ensure_ascii=False,
            )
            + "\n\n"
        )
        await asyncio.sleep(0.1)

        plan = call_planner(user_message)

        tasks = []
        for task in plan.get("子任务", []):
            tasks.append(
                {
                    "id": task.get("序号"),
                    "description": task.get("任务描述"),
                    "status": "pending",
                    "needsTool": task.get("需要工具", "none") != "none",
                }
            )

        yield (
            "data: "
            + json.dumps(
                {
                    "type": "plan",
                    "tasks": tasks,
                    "analysis": plan.get("分析", ""),
                },
                ensure_ascii=False,
            )
            + "\n\n"
        )
        await asyncio.sleep(0.1)

        tool_results = []
        for task in plan.get("子任务", []):
            task_num = task.get("序号")
            task_desc = task.get("任务描述", "")
            tool_name = task.get("需要工具", "none")
            tool_params = task.get("工具参数", {})

            yield (
                "data: "
                + json.dumps(
                    {"type": "task_start", "task_id": task_num},
                    ensure_ascii=False,
                )
                + "\n\n"
            )
            await asyncio.sleep(0.1)

            if tool_name == "web_search":
                query = tool_params.get("query", "")
                if query:
                    result = execute_tool("web_search", query=query)
                    tool_results.append(
                        {
                            "序号": task_num,
                            "任务描述": task_desc,
                            "工具": tool_name,
                            "结果": result,
                        }
                    )

            yield (
                "data: "
                + json.dumps(
                    {"type": "task_complete", "task_id": task_num},
                    ensure_ascii=False,
                )
                + "\n\n"
            )
            await asyncio.sleep(0.1)

        yield (
            "data: "
            + json.dumps(
                {
                    "type": "status",
                    "message": "正在生成初步回答...",
                    "stage": "executing",
                },
                ensure_ascii=False,
            )
            + "\n\n"
        )
        await asyncio.sleep(0.1)

        draft_message, reasoning_content = call_executor(
            user_message, plan, tool_results
        )

        yield (
            "data: "
            + json.dumps(
                {
                    "type": "status",
                    "message": "正在校验和优化回答...",
                    "stage": "verifying",
                },
                ensure_ascii=False,
            )
            + "\n\n"
        )
        await asyncio.sleep(0.1)

        verified_message = call_verifier(
            user_message, plan, tool_results, draft_message
        )

        result = {
            "type": "complete",
            "message": verified_message,
            "reasoning": reasoning_content,
            "plan": plan,
            "timestamp": datetime.now().strftime("%H:%M:%S"),
        }
        yield f"data: {json.dumps(result, ensure_ascii=False)}\n\n"

    except Exception as exc:
        error_result = {"type": "error", "message": str(exc)}
        yield f"data: {json.dumps(error_result, ensure_ascii=False)}\n\n"


@app.get("/")
async def root():
    """API根路径"""
    return {
        "message": "Manus Chat API with DeepSeek + Planner is running",
        "version": "3.1.0",
        "model": Config.DEEPSEEK_MODEL,
        "features": ["planner", "task_decomposition", "tools", "web_search", "streaming"],
    }


@app.post("/api/chat/stream")
async def chat_stream(data: ChatMessage):
    """
    流式聊天接口，支持实时进度更新
    """
    print("\n" + "=" * 80)
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 📥 收到用户消息:")
    print(f"内容: {data.message}")
    print("=" * 80)

    return StreamingResponse(
        chat_stream_generator(data.message),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@app.post("/api/chat", response_model=ChatResponse)
async def chat(data: ChatMessage):
    """
    普通聊天接口（非流式）
    """
    try:
        print("\n" + "=" * 80)
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 📥 收到用户消息:")
        print(f"内容: {data.message}")
        print("=" * 80)

        plan = call_planner(data.message)

        tool_results = []
        has_tool_tasks = any(
            task.get("需要工具", "none") != "none" for task in plan.get("子任务", [])
        )
        if has_tool_tasks:
            tool_results = execute_tasks(plan)

        draft_message, reasoning_content = call_executor(
            data.message, plan, tool_results
        )

        print("🔍 正在调用 Verifier 进行校验...")
        verified_message = call_verifier(
            data.message, plan, tool_results, draft_message
        )

        return ChatResponse(
            message=verified_message,
            reasoning=reasoning_content,
            plan=plan,
            timestamp=datetime.now().strftime("%H:%M:%S"),
        )

    except Exception as exc:
        print(f"❌ 错误: {str(exc)}")
        raise HTTPException(status_code=500, detail=str(exc))


if __name__ == "__main__":
    import uvicorn

    print("=" * 80)
    print("🚀 启动 Manus Chat 后端服务")
    print("   集成 DeepSeek Reasoner + Planner + Tools + Streaming")
    print("=" * 80)
    print("📍 API地址: http://localhost:8000")
    print("📚 API文档: http://localhost:8000/docs")
    print(f"🤖 AI模型: {Config.DEEPSEEK_MODEL}")
    print("🧠 Planner: deepseek-chat (快速任务规划)")
    print("🔧 可用工具: web_search")
    print("📡 支持流式响应: /api/chat/stream")
    print(f"🔑 API Key: {'已配置 ✓' if Config.DEEPSEEK_API_KEY else '未配置 ✗'}")
    print("=" * 80)
    print()
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
