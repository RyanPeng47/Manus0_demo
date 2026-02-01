"""
工具定义模块
维护所有可供 AI 模型调用的工具
"""

from duckduckgo_search import DDGS
from typing import Optional
import os
from datetime import datetime

# 工具列表定义（符合 OpenAI Function Calling 格式）
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "web_search",
            "description": "搜索互联网获取最新信息。当用户询问需要实时数据、最新资讯、天气、新闻、股票价格等需要联网查询的问题时使用此工具。",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "搜索关键词，应该是简洁明确的搜索词组，例如：'2025年人工智能最新进展'、'今天北京天气'、'比特币实时价格'"
                    },
                    "max_results": {
                        "type": "integer",
                        "description": "返回的最大搜索结果数量，默认为 5",
                        "default": 5
                    }
                },
                "required": ["query"]
            }
        }
    }
]


def get_tools():
    """
    获取所有可用的工具列表

    Returns:
        list: 工具定义列表，符合 OpenAI function calling 格式
    """
    return TOOLS


def get_tool_by_name(tool_name: str):
    """
    根据工具名称获取工具定义

    Args:
        tool_name: 工具名称

    Returns:
        dict: 工具定义，如果不存在则返回 None
    """
    for tool in TOOLS:
        if tool["function"]["name"] == tool_name:
            return tool
    return None


# ============================================================================
# 工具实现：DuckDuckGo 搜索
# ============================================================================

def execute_web_search_duckduckgo(query: str, max_results: int = 5):
    """
    使用 DuckDuckGo 执行网络搜索（带 HTML 回退和天气专用通道）
    """
    import time
    import random
    import requests
    import re
    import html

    # 0. 【特权通道】天气查询优化
    # 如果是查天气，直接用 wttr.in，比搜索更准更稳
    if "天气" in query or "weather" in query.lower():
        try:
            print("🚀 [特权通道] 检测到天气查询，使用 wttr.in 接口")
            # 提取城市名（简单处理，取前两个字或默认北京）
            city_match = re.search(r"([\u4e00-\u9fa5]{2,})", query)
            city = city_match.group(1) if city_match else "Beijing"
            if "北京" in query: city = "Beijing"
            if "上海" in query: city = "Shanghai"
            if "深圳" in query: city = "Shenzhen"
            if "广州" in query: city = "Guangzhou"
            
            # 使用 wttr.in JSON 格式
            url = f"https://wttr.in/{city}?format=3"
            proxies = {"http": os.getenv("HTTP_PROXY"), "https": os.getenv("HTTPS_PROXY")}
            
            # wttr.in 不一定需要代理，尝试直连，失败再走代理
            try:
                r = requests.get(url, timeout=5)
            except:
                if proxies["http"]:
                    r = requests.get(url, proxies=proxies, timeout=5)
                else:
                    raise

            if r.status_code == 200:
                weather_info = r.text.strip()
                return {
                    "success": True,
                    "engine": "wttr.in",
                    "query": query,
                    "results": [{
                        "title": f"【实时天气】{city}",
                        "snippet": f"当前天气: {weather_info} (来源: wttr.in)",
                        "url": f"https://wttr.in/{city}"
                    }],
                    "total_results": 1,
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                }
        except Exception as e:
            print(f"⚠️ wttr.in 天气查询失败: {e}，将回退到普通搜索")

    # 从环境变量读取代理配置
    proxy = os.getenv("HTTP_PROXY") or os.getenv("HTTPS_PROXY")
    
    # -----------------------------------------------------------
    # 策略 1: 使用 duckduckgo_search 库 (Text & News)
    # -----------------------------------------------------------
    def try_library_search(query, max_results):
        try:
            with DDGS(proxy=proxy, timeout=20) as ddgs:
                return list(ddgs.text(query, max_results=max_results, region="wt-wt")), "text"
        except Exception as exc_text:
            try:
                with DDGS(proxy=proxy, timeout=20) as ddgs:
                    return list(ddgs.news(query, max_results=max_results)), "news"
            except Exception as exc_news:
                raise RuntimeError(
                    f"DDG text/news 均失败: text={exc_text} | news={exc_news}"
                ) from exc_news

    # -----------------------------------------------------------
    # 策略 2: 直接请求 HTML 页面 (模拟浏览器)
    # -----------------------------------------------------------
    def try_html_scraping(query, max_results):
        print("🛡️ 触发 HTML 网页抓取兜底策略...")
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8"
        }
        data = {"q": query}
        proxies = {"http": proxy, "https": proxy} if proxy else None
        results = []

        # 通道 A: html.duckduckgo.com
        url = "https://html.duckduckgo.com/html/"
        resp = requests.post(url, data=data, headers=headers, proxies=proxies, timeout=10)
        if resp.status_code != 200 or "result__a" not in resp.text:
            resp = requests.get(url, params=data, headers=headers, proxies=proxies, timeout=10)

        matches = re.findall(
            r'<a class="result__a"[^>]*href="([^"]+)"[^>]*>(.*?)</a>',
            resp.text,
            re.S,
        )
        snippets = re.findall(r'class="result__snippet"[^>]*>(.*?)</', resp.text, re.S)

        for i, (link, title) in enumerate(matches[:max_results]):
            clean_title = re.sub(r"<[^>]+>", "", title)
            clean_title = html.unescape(clean_title).strip()
            snippet_raw = snippets[i] if i < len(snippets) else ""
            clean_snippet = re.sub(r"<[^>]+>", "", snippet_raw)
            clean_snippet = html.unescape(clean_snippet).strip() or "点击查看详情..."
            results.append(
                {
                    "title": clean_title,
                    "snippet": clean_snippet,
                    "url": link,
                }
            )

        # 通道 B: lite.duckduckgo.com
        if not results:
            lite_url = "https://lite.duckduckgo.com/lite/"
            lite_resp = requests.post(
                lite_url, data=data, headers=headers, proxies=proxies, timeout=10
            )
            # 结果格式: <a rel="nofollow" class="result-link" href="...">Title</a>
            lite_matches = re.findall(
                r'class="result-link"[^>]*href="([^"]+)"[^>]*>(.*?)</a>',
                lite_resp.text,
                re.S,
            )
            for link, title in lite_matches[:max_results]:
                clean_title = re.sub(r"<[^>]+>", "", title)
                clean_title = html.unescape(clean_title).strip()
                results.append(
                    {
                        "title": clean_title,
                        "snippet": "点击查看详情...",
                        "url": link,
                    }
                )

        if not results:
            raise Exception("未解析到 HTML 结果")

        return results, "html_scraping"

    # ================= 执行逻辑 =================
    try:
        # 1. 优先尝试库 API
        # 轻微抖动，降低触发 DDG 频率限制的概率
        time.sleep(random.uniform(0.4, 1.1))
        print("🔍 [1/2] 尝试标准 API 搜索...")
        try:
            results, search_type = try_library_search(query, max_results)
        except RuntimeError as exc:
            if "Ratelimit" in str(exc) or "202" in str(exc):
                print("⏳ 触发频率限制，等待后重试一次...")
                time.sleep(random.uniform(1.5, 2.8))
                results, search_type = try_library_search(query, max_results)
            else:
                raise
        
        # 格式化 API 结果
        formatted_results = []
        for r in results:
            formatted_results.append({
                "title": r.get("title", ""),
                "snippet": r.get("body", r.get("snippet", "")),
                "url": r.get("href", r.get("url", ""))
            })
            
    except Exception as e_api:
        print(f"❌ API 搜索失败: {e_api}")
        try:
            # 2. 失败则尝试 HTML 抓取
            print("🔍 [2/2] 尝试 HTML 抓取搜索...")
            formatted_results, search_type = try_html_scraping(query, max_results)
        except Exception as e_html:
            print(f"❌ HTML 抓取失败: {e_html}")
            # 全部失败
            return {
                "success": False,
                "engine": "duckduckgo",
                "query": query,
                "error": f"所有通道均失效。API: {e_api} | HTML: {e_html}",
                "hint": "请检查代理连接是否稳定",
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }

    print(f"✅ {search_type} 搜索成功，获取 {len(formatted_results)} 条结果")
    return {
        "success": True,
        "engine": "duckduckgo",
        "search_type": search_type,
        "query": query,
        "results": formatted_results,
        "total_results": len(formatted_results),
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }


# ============================================================================
# 工具实现：Bing 搜索（HTML 抓取，无需 API Key）
# ============================================================================

def execute_web_search_bing(query: str, max_results: int = 5):
    """
    使用 Bing 执行网络搜索（HTML 抓取）

    Args:
        query: 搜索关键词
        max_results: 返回的最大结果数量

    Returns:
        dict: 搜索结果
    """
    import html
    import re
    import requests

    proxy = os.getenv("HTTP_PROXY") or os.getenv("HTTPS_PROXY")
    proxies = {"http": proxy, "https": proxy} if proxy else None

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/122.0.0.0 Safari/537.36"
        ),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
    }

    url = "https://www.bing.com/search"
    params = {"q": query, "count": max_results}

    resp = requests.get(url, params=params, headers=headers, proxies=proxies, timeout=10)
    if resp.status_code != 200:
        return {
            "success": False,
            "engine": "bing",
            "query": query,
            "error": f"HTTP {resp.status_code}",
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }

    results = []
    blocks = re.findall(r'<li class="b_algo".*?</li>', resp.text, re.S)
    for block in blocks:
        title_match = re.search(
            r"<h2>.*?<a href=\"([^\"]+)\"[^>]*>(.*?)</a>",
            block,
            re.S,
        )
        if not title_match:
            continue
        link = title_match.group(1)
        title = html.unescape(re.sub(r"<[^>]+>", "", title_match.group(2))).strip()
        snippet_match = re.search(r"<p>(.*?)</p>", block, re.S)
        snippet = ""
        if snippet_match:
            snippet = html.unescape(re.sub(r"<[^>]+>", "", snippet_match.group(1))).strip()
        if not snippet:
            snippet = "点击查看详情..."
        results.append({"title": title, "snippet": snippet, "url": link})
        if len(results) >= max_results:
            break

    if not results:
        return {
            "success": False,
            "engine": "bing",
            "query": query,
            "error": "未解析到 Bing 结果",
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }

    return {
        "success": True,
        "engine": "bing",
        "query": query,
        "results": results,
        "total_results": len(results),
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }


# ============================================================================
# 工具实现：Tavily 搜索（可选，需要 API Key）
# ============================================================================

def execute_web_search_tavily(query: str, max_results: int = 5):
    """
    使用 Tavily 执行网络搜索（需要 API Key）

    Args:
        query: 搜索关键词
        max_results: 返回的最大结果数量

    Returns:
        dict: 搜索结果
    """
    try:
        from tavily import TavilyClient

        api_key = os.getenv("TAVILY_API_KEY")
        if not api_key:
            return {
                "success": False,
                "engine": "tavily",
                "query": query,
                "error": "TAVILY_API_KEY 未配置",
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }

        client = TavilyClient(api_key=api_key)
        response = client.search(query=query, max_results=max_results)

        # 格式化结果
        formatted_results = []
        for result in response.get("results", []):
            formatted_results.append({
                "title": result.get("title", ""),
                "snippet": result.get("content", ""),
                "url": result.get("url", "")
            })

        return {
            "success": True,
            "engine": "tavily",
            "query": query,
            "results": formatted_results,
            "total_results": len(formatted_results),
            "answer": response.get("answer", ""),  # Tavily 提供的 AI 生成答案
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

    except Exception as e:
        return {
            "success": False,
            "engine": "tavily",
            "query": query,
            "error": str(e),
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }


# ============================================================================
# 工具执行入口
# ============================================================================

def execute_web_search(query: str, max_results: int = 5, engine: Optional[str] = None):
    """
    执行网络搜索

    Args:
        query: 搜索关键词
        max_results: 返回的最大结果数量
        engine: 搜索引擎选择 ("duckduckgo", "tavily")，默认使用环境变量配置

    Returns:
        dict: 搜索结果
    """
    # 如果没有指定引擎，从环境变量读取
    if engine is None:
        engine = os.getenv("SEARCH_ENGINE", "duckduckgo").lower()

    if engine == "tavily":
        return execute_web_search_tavily(query, max_results)
    if engine == "bing":
        return execute_web_search_bing(query, max_results)

    # 默认使用 DuckDuckGo，若遇到频率限制则兜底 Bing
    result = execute_web_search_duckduckgo(query, max_results)
    if (
        not result.get("success")
        and isinstance(result.get("error"), str)
        and ("Ratelimit" in result["error"] or "202" in result["error"])
    ):
        fallback = execute_web_search_bing(query, max_results)
        if fallback.get("success"):
            fallback["fallback_from"] = "duckduckgo"
            return fallback
    return result


def execute_tool(tool_name: str, **kwargs):
    """
    执行指定的工具

    Args:
        tool_name: 工具名称
        **kwargs: 工具参数

    Returns:
        dict: 工具执行结果
    """
    if tool_name == "web_search":
        return execute_web_search(**kwargs)
    else:
        return {
            "success": False,
            "error": f"未知的工具: {tool_name}",
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
