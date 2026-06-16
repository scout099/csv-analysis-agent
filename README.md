# CSV Data Analysis AI Agent

一个最小但完整的 **AI Agent**：给它一个 CSV 文件和一个自然语言问题，它会自主**理解问题 → 编写 pandas 代码 → 执行 → 用人话回答**。

演示了 AI Agent 的核心机制 **Tool Use（工具调用）**：大模型本身不会计算数据，但赋予它一个"运行 Python 代码"的工具后，它就能自己写代码、调用工具、获取结果并给出最终回答。

## 效果演示

```
$ python agent.py sales.csv "哪个月的总销售额最高？"

问题：哪个月的总销售额最高？
==================================================

[Agent 写的代码]
result = df.groupby("month")["sales"].sum().sort_values(ascending=False)
print(result)

[执行结果]
month
Apr    30500
May    30000
...

[最终回答]
4月（Apr）的总销售额最高，为 30500。
==================================================
```

## 工作原理

```
用户问题
   ↓
大模型理解问题 → 决定调用 run_python 工具，并生成 pandas 代码
   ↓
本地执行代码，捕获输出
   ↓
结果返回给大模型
   ↓
大模型用自然语言总结答案
```

这个"模型决策 → 调用工具 → 接收结果 → 继续"的循环，就是 Agent 能够自主完成多步骤任务的核心。

## 技术栈

- Python
- OpenRouter API（兼容 OpenAI 接口，使用免费模型）
- pandas
- Function Calling / Tool Use

## 使用方法

1. 安装依赖：
   ```bash
   pip install -r requirements.txt
   ```

2. 设置 API Key（从 openrouter.ai 获取）：
   ```bash
   export OPENROUTER_API_KEY='你的key'
   ```

3. 运行：
   ```bash
   python agent.py sales.csv "哪个月的总销售额最高？"
   ```

## 文件说明

- `agent.py` —— Agent 主程序（工具定义 + Agent 循环）
- `sales.csv` —— 示例数据
- `requirements.txt` —— 依赖列表

## 后续可扩展方向

- 增加画图工具（让 Agent 自动生成图表）
- 支持多文件、多表关联分析
- 加入对话记忆，支持连续追问
