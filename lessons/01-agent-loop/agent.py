"""第 1 课完整版。先照 README.md 一步步自己敲，跑不通时再对照这里。"""


# 工具：就是普通的 Python 函数
def get_order(order_id):
    orders = {"A100": "蓝牙耳机，199 元，3 天前签收"}
    return orders.get(order_id, "没有这个订单")


def get_policy(topic):
    policies = {"退款": "签收 7 天内可以无理由退款"}
    return policies.get(topic, "没有相关政策")


# 工具清单：用名字找到函数
TOOLS = {"get_order": get_order, "get_policy": get_policy}


# 假模型：模仿大模型的行为，不联网、不花钱
def fake_model(messages):
    # 先把 messages 里已有的工具结果找出来
    results = {}
    for message in messages:
        if message["role"] == "tool":
            for result in message["results"]:
                results[result["id"]] = result["content"]

    if "call_1" not in results:
        return {"role": "assistant", "text": "我先查订单。",
                "tool_calls": [{"id": "call_1", "name": "get_order", "args": {"order_id": "A100"}}]}
    if "call_2" not in results:
        return {"role": "assistant", "text": "再查退款政策。",
                "tool_calls": [{"id": "call_2", "name": "get_policy", "args": {"topic": "退款"}}]}
    return {"role": "assistant",
            "text": f"订单：{results['call_1']}。政策：{results['call_2']}。可以退款，需要人工确认。",
            "tool_calls": []}


# Harness：把上面的几步放进循环
def run_agent(model, tools, task, max_steps=10):
    messages = [{"role": "user", "text": task}]

    for step in range(max_steps):
        reply = model(messages)
        messages.append(reply)
        print(f"第 {step + 1} 步，模型说：{reply['text']}")

        if not reply["tool_calls"]:          # 不要工具了，说明做完了
            return reply["text"]

        results = []
        for call in reply["tool_calls"]:
            try:
                content = tools[call["name"]](**call["args"])
            except Exception as error:
                content = f"工具执行失败：{error!r}"
            print(f"    执行 {call['name']} {call['args']} 得到：{content}")
            results.append({"id": call["id"], "content": content})
        messages.append({"role": "tool", "results": results})

    raise RuntimeError("超过最大步数")


if __name__ == "__main__":
    print("最终回答：", run_agent(fake_model, TOOLS, "订单 A100 能退款吗？"))
