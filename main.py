from tools import get_attration, get_weather, available_tools
from ai import OpenAICompatibleClient
import re
from dotenv import load_dotenv
import os
from system_prompt import AGENT_SYSTEM_PROMPT


def main():
    load_dotenv(dotenv_path='.env')
    API_KEY = os.getenv("API_KEY")
    BASE_URL = os.getenv("BASE_URL")
    MODEL_ID = os.getenv("MODEL_ID")
    TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
    llm = OpenAICompatibleClient(
        model=MODEL_ID,
        api_key=API_KEY,
        base_url=BASE_URL
    )

    user_prompt = "你好，请帮我查询下今天南京的天气，然后根据天气推荐在南京适合去的景点"
    prompt_history = [f"用户请求：{user_prompt}"]

    print(f"用户输入：{user_prompt}\n" + "="*48)

    for i in range(5):
        print(f"--- 循环 {i+1} ---\n")
        full_prompt = "\n".join(prompt_history)
        llm_output = llm.generate(full_prompt, system_prompt=AGENT_SYSTEM_PROMPT)
        print(f"模型输出：\n{llm_output}\n")
        prompt_history.append(llm_output)

        action_match = re.search(r"Action: (.*)", llm_output, re.DOTALL)
        if not action_match:
            print("解析错误，模型输出未找到Action")
            break
        action_str = action_match.group(1).strip()

        if action_str.startswith("finish"):
            final_answer = re.search(r'finish\(answer="(.*)"\)', action_str).group(1)
            print(f"任务完成：最终答案为：{final_answer}")
            break

        tool_name = re.search(r"(\w+)\(", action_str).group(1)
        args_str = re.search(r"\((.*)\)", action_str).group(1)
        kwargs = dict(re.findall(r'(\w+)="([^"]*)"', args_str))

        if tool_name in available_tools:
            observation = available_tools[tool_name](**kwargs)
        else:
            observation = f"错误：未定义的工具 '{tool_name}'"

        observation_str = f"Observation: {observation}"
        print(f"{observation_str}\n" + "="*48)
        prompt_history.append(observation_str)


if __name__ == "__main__":
    main()