"""第 1 课：手写 Agent 循环。

这里的"模型"是假的，按固定逻辑回复，所以不需要 API Key。
你只需要完成 run_agent 里的 TODO。
"""


# ---------- 工具：就是普通的 Python 函数 ----------

def get_order(order_id):
    orders = {"A100": "A100：蓝牙耳机，199 元，3 天前签收"}
    return orders.get(order_id, "没有这个订单")


def get_policy(topic):
    policies = {"退款": "签收 7 天内可以无理由退款"}
    return policies.get(topic, "没有相关政策")


TOOLS = {"get_order": get_order, "get_policy": get_policy}


# ---------- 假模型：和真模型一样，只能看到你传给它的 messages ----------

def fake_model(messages):
    results = {}
    for message in messages:
        if message["role"] == "tool":
            for result in message["results"]:
                results[result["id"]] = result["content"]

    if "call_1" not in results:
        return _ask_tool("call_1", "get_order", {"order_id": "A100"}, "我先查订单。")
    if "call_2" not in results:
        return _ask_tool("call_2", "get_policy", {"topic": "退款"}, "再查退款政策。")
    return {
        "role": "assistant",
        "text": f"订单：{results['call_1']}。政策：{results['call_2']}。可以退款，需要人工确认。",
        "tool_calls": [],
    }


def _ask_tool(call_id, name, args, text):
    return {
        "role": "assistant",
        "text": text,
        "tool_calls": [{"id": call_id, "name": name, "args": args}],
    }


# ---------- Harness：你来写 ----------

def run_agent(model, tools, task, max_steps=10):
    """让模型借助工具完成 task，返回它最终的文字回答。"""
    messages = [{"role": "user", "text": task}]

    # TODO: 写一个最多循环 max_steps 次的循环，每次：
    #   1. 调用 model(messages) 拿到回复 reply，把 reply 追加到 messages
    #   2. 如果 reply["tool_calls"] 是空列表，说明做完了，返回 reply["text"]
    #   3. 否则对每个 call：用 call["name"] 在 tools 里找到函数，用 call["args"] 调用它
    #   4. 把本轮所有结果放进同一条消息，追加到 messages：
    #      {"role": "tool", "results": [{"id": call["id"], "content": 函数返回值}, ...]}
    # 循环用完还没返回，就 raise RuntimeError
    raise NotImplementedError


if __name__ == "__main__":
    print(run_agent(fake_model, TOOLS, "订单 A100 能退款吗？"))
