import requests
import json
import os
from tavily import TavilyClient


def get_attration(city: str, weather: str) -> str:
    """
    根据城市和天气，使用 searchAP 搜索并返回优化后的景点推荐
    """
    api_key = os.environ.get("TAVILY_API_KEY")
    if not api_key:
        return "error, not have TAVILY_API_KEY"

    tavily = TavilyClient(api_key=api_key)

    query = f"{city} 在 {weather} 天气下最值得去的旅游地点"
    try:
        response = tavily.search(query=query, search_depth="basic", include_answer=True)
        if response.get("answer"):
            return response["answer"]
        formatted_results = []
        for result in response.get("results", []):
            formatted_results.append(f"-{result['title']}:{result['content']}")
        if not formatted_results:
            return "sorry, can't find"

        return "已经搜索到一下信息，\n" + "\n".join(formatted_results)
    except Exception as e:
        return f"error: tavily search has wrong -{e}"


def get_weather(city: str) -> str:
    """
    通过调用wttr.in API 查询天气
    """
    url = f"https://wttr.in/{city}?format=j1"

    try:
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()

        current_condition = data['current_condition'][0]
        weather_desc = current_condition['weatherDesc'][0]
        temp_c = current_condition['temp_C']

        return f"{city}当前天气：{weather_desc}, 气温{temp_c}摄氏度"
    except requests.exceptions.RequestException as e:
        return f"错误：查询天气出现网络问题-{e}"
    except (KeyError, IndexError) as e:
        return f"错误：解析天气数据失败-{e}"


available_tools = {
    "get_weather": get_weather,
    "get_attraction": get_attration
}

