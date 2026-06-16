"""
CSV 数据分析 AI Agent (OpenRouter 免费版)
==========================================
一个最小但完整的 AI Agent：你给它一个 CSV 文件和一个自然语言问题，
它会自主理解问题 → 编写 pandas 代码 → 执行 → 返回答案。

核心 Agent 概念：Tool Use（工具调用）。
大模型本身不会算数据，但我们给它一个"运行 Python 代码"的工具，
它就能自己写代码、调用工具、拿到结果、再用人话回答你。

使用 OpenRouter 的免费模型（兼容 OpenAI 接口）。

运行方式：
    python agent.py data.csv "哪个月的销售额最高？"
"""

import os
import sys
import io
import json
import contextlib
import pandas as pd
from openai import OpenAI

MODEL = "openai/gpt-oss-20b:free"

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "run_python",
            "description": (
                "在已加载 CSV 数据的环境中执行 Python (pandas) 代码。"
                "数据已经存在名为 `df` 的 DataFrame 中，可直接使用。"
                "代码的输出请用 print() 打印出来。"
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "code": {
                        "type": "string",
                        "description": "要执行的 Python 代码，使用 pandas 操作 df 并 print 结果",
                    }
                },
                "required": ["code"],
            },
        },
    }
]


def run_python(code, df):
    buffer = io.StringIO()
    local_vars = {"df": df, "pd": pd}
    try:
        with contextlib.redirect_stdout(buffer):
            exec(code, {"pd": pd}, local_vars)
        output = buffer.getvalue()
        return output if output.strip() else "（代码已执行，但没有 print 输出）"
    except Exception as e:
        return f"代码执行出错：{type(e).__name__}: {e}"


def run_agent(csv_path, question):
    try:
        df = pd.read_csv(csv_path)
    except Exception as e:
        print(f"无法读取 CSV 文件：{e}")
        return

    data_preview = (
        f"CSV 文件 '{csv_path}' 已加载为 DataFrame `df`。\n"
        f"列名：{list(df.columns)}\n"
        f"形状：{df.shape[0]} 行 × {df.shape[1]} 列\n"
        f"前 3 行预览：\n{df.head(3).to_string()}"
    )

    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=os.environ.get("OPENROUTER_API_KEY"),
    )

    messages = [
        {
            "role": "user",
            "content": f"{data_preview}\n\n用户的问题是：{question}\n\n"
            f"请通过编写并执行 Python 代码来分析数据并回答。",
        }
    ]

    print(f"\n问题：{question}\n" + "=" * 50)

    while True:
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=TOOLS,
        )
        msg = response.choices[0].message
        messages.append(msg)

        if msg.tool_calls:
            for tc in msg.tool_calls:
                args = json.loads(tc.function.arguments)
                code = args["code"]
                print(f"\n[Agent 写的代码]\n{code}")
                result = run_python(code, df)
                print(f"\n[执行结果]\n{result}")
                messages.append({
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "content": result,
                })
        else:
            print(f"\n[最终回答]\n{msg.content}\n" + "=" * 50)
            break


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print('用法：python agent.py <csv文件路径> "<你的问题>"')
        sys.exit(1)

    if not os.environ.get("OPENROUTER_API_KEY"):
        print("错误：未设置 OPENROUTER_API_KEY 环境变量。")
        print("请先运行：export OPENROUTER_API_KEY='你的key'")
        sys.exit(1)

    run_agent(sys.argv[1], sys.argv[2])
