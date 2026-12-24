# 第 1 课：从零搭一个最小的 Agent

做出来的东西：一个会"查订单 → 查政策 → 回答能不能退款"的小 Agent。
用假模型，不需要 API Key，不花钱。按顺序一步步做，每步跑通再往下。

## 全景

```
问题 → 问模型 → 模型说要用哪个工具 → 你的程序执行工具 → 结果交回模型 → …… → 最终回答
```

"你的程序"就是 Harness。

## 第 0 步：装两个软件

1. Python（3.10 以上）：从 https://www.python.org/downloads/ 下载安装。
   **Windows 安装界面第一页一定勾选 "Add python.exe to PATH"。**
2. 编辑器 VS Code：从 https://code.visualstudio.com/ 下载安装。

检查是否装好：

- Windows：开始菜单搜"命令提示符"，打开后输入 `python --version`
- Mac：打开"终端"，输入 `python3 --version`

应该看到类似 `Python 3.12.4`。

## 第 1 步：建第一个文件

1. 在桌面新建文件夹 `my-agent`。
2. 打开 VS Code → 文件 → 打开文件夹 → 选 `my-agent`。
3. 左侧点"新建文件"图标，命名为 `agent.py`。
4. 输入下面一行，保存（Windows 按 Ctrl+S，Mac 按 Cmd+S）：

```python
print("你好，Agent")
```

5. 菜单 → 终端 → 新建终端，在下方窗口输入 `python agent.py`（Mac 用 `python3 agent.py`）。

应该看到：`你好，Agent`

常见报错：

| 报错 | 原因和办法 |
|---|---|
| `'python' 不是内部或外部命令` | 安装时没勾 PATH，重装并勾选 |
| `SyntaxError: invalid character` | 用了中文引号或括号，代码里的标点必须是英文的 |
| `No such file or directory` | 终端不在 `my-agent` 里，先用 VS Code 打开这个文件夹再开终端 |

## 第 2 步：写两个工具

"工具"就是普通的 Python 函数。把 `agent.py` 的内容全部换成：

```python
# 工具：就是普通的 Python 函数
def get_order(order_id):
    orders = {"A100": "蓝牙耳机，199 元，3 天前签收"}
    return orders.get(order_id, "没有这个订单")


def get_policy(topic):
    policies = {"退款": "签收 7 天内可以无理由退款"}
    return policies.get(topic, "没有相关政策")


# 工具清单：用名字找到函数
TOOLS = {"get_order": get_order, "get_policy": get_policy}

print(TOOLS["get_order"]("A100"))
print(TOOLS["get_order"]("B999"))
```

逐行解释：

- `#` 开头是注释，给人看的，不会运行。
- `def get_order(order_id):` 定义函数 `get_order`，它需要一个参数 `order_id`。
- 缩进 4 个空格的行属于这个函数。Python 靠缩进分层，不能随便删。
- `orders = {...}` 是字典（键 → 值），这里假装它是订单数据库。
- `orders.get(order_id, "没有这个订单")` 按订单号查，查不到就用后面的默认值。
- `return` 把结果交给调用它的地方。
- `TOOLS = {...}` 是工具清单。`get_order` 后面没有括号：存的是函数本身，不是运行结果。
- `TOOLS["get_order"]("A100")` 先按名字取出函数，再调用它。

为什么要有 `TOOLS`：模型只能输出文字，它给你的是 `"get_order"` 这几个字，你的程序要靠这个名字找到真正的函数。

运行后应该看到：

```
蓝牙耳机，199 元，3 天前签收
没有这个订单
```

## 第 3 步：加一个假模型

删掉最后两行 `print`，在文件末尾加上：

```python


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


messages = [{"role": "user", "text": "订单 A100 能退款吗？"}]
reply = fake_model(messages)
print(reply)
```

解释：

- `messages` 是一个列表，按顺序记录对话。每条是一个字典，`role` 表示谁说的：`user`（用户）、`assistant`（模型）、`tool`（工具结果）。
- `fake_model` 只看 `messages` 决定下一步。和真模型一样，它什么都不记得。
- `tool_calls` 是模型"想调用哪个工具、参数是什么"。`id` 用来把结果和请求对上。
- `f"..."` 是格式化字符串，花括号里放变量。

应该看到：

```
{'role': 'assistant', 'text': '我先查订单。', 'tool_calls': [{'id': 'call_1', 'name': 'get_order', 'args': {'order_id': 'A100'}}]}
```

重点：模型什么都没执行，它只是提出了要求。

## 第 4 步：手动执行一次工具调用

把最后三行（`messages = ...`、`reply = ...`、`print(reply)`）换成：

```python
messages = [{"role": "user", "text": "订单 A100 能退款吗？"}]

# 1. 问模型
reply = fake_model(messages)
messages.append(reply)

# 2. 执行它要的工具
call = reply["tool_calls"][0]
function = TOOLS[call["name"]]          # 按名字找到函数
content = function(**call["args"])      # 等于 get_order(order_id="A100")

# 3. 把结果记进 messages
messages.append({"role": "tool", "results": [{"id": call["id"], "content": content}]})

# 4. 再问一次模型
reply = fake_model(messages)
print("工具结果：", content)
print("模型下一步：", reply["text"], reply["tool_calls"])
```

解释：

- `messages.append(...)` 在列表末尾加一条。
- `reply["tool_calls"][0]` 取第 1 个工具请求（编号从 0 开始）。
- `**call["args"]` 把字典 `{"order_id": "A100"}` 展开成参数 `order_id="A100"`。

应该看到：

```
工具结果： 蓝牙耳机，199 元，3 天前签收
模型下一步： 再查退款政策。 [{'id': 'call_2', 'name': 'get_policy', 'args': {'topic': '退款'}}]
```

模型看到订单结果后，提出了下一个要求。

## 第 5 步：放进循环，这就是 Agent

第 4 步是手动走了一轮。现在让程序自己一直走。
把从 `messages = [...]` 开始到结尾的内容全部换成：

```python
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
            content = tools[call["name"]](**call["args"])
            print(f"    执行 {call['name']} {call['args']} 得到：{content}")
            results.append({"id": call["id"], "content": content})
        messages.append({"role": "tool", "results": results})

    raise RuntimeError("超过最大步数")


if __name__ == "__main__":
    print("最终回答：", run_agent(fake_model, TOOLS, "订单 A100 能退款吗？"))
```

解释：

- `for step in range(max_steps):` 最多转 10 圈。
- `if not reply["tool_calls"]:` 空列表在 Python 里算"假"，表示模型不再要工具。
- `for call in ...` 模型一次可能要好几个工具，逐个执行，结果放进同一条消息。
- `raise RuntimeError(...)` 转满了还没结束，就报错停下。
- `if __name__ == "__main__":` 只有直接运行这个文件时才执行下面的代码，被别的文件引用时不执行。

应该看到：

```
第 1 步，模型说：我先查订单。
    执行 get_order {'order_id': 'A100'} 得到：蓝牙耳机，199 元，3 天前签收
第 2 步，模型说：再查退款政策。
    执行 get_policy {'topic': '退款'} 得到：签收 7 天内可以无理由退款
第 3 步，模型说：订单：蓝牙耳机，199 元，3 天前签收。政策：签收 7 天内可以无理由退款。可以退款，需要人工确认。
最终回答： 订单：蓝牙耳机，199 元，3 天前签收。政策：签收 7 天内可以无理由退款。可以退款，需要人工确认。
```

## 第 6 步：故意改坏一次

在 `messages.append({"role": "tool", "results": results})` 这一行最前面加 `#`，保持缩进，再运行。

应该看到：它一直说"我先查订单"，到第 10 步后报 `RuntimeError: 超过最大步数`。

原因：模型看不到结果，以为还没查过。`max_steps` 防止它无限循环（真模型会一直扣费）。

做完把 `#` 去掉。

## 第 7 步：工具出错时程序不能崩

先看问题：在 `fake_model` 里把 `"name": "get_policy"` 改成 `"name": "get_polic"`（故意少个 y），运行。程序会崩掉，最后一行是 `KeyError: 'get_polic'`。

修法：把 `for call in reply["tool_calls"]:` 这一段换成下面这样，注意缩进对齐：

```python
        for call in reply["tool_calls"]:
            try:
                content = tools[call["name"]](**call["args"])
            except Exception as error:
                content = f"工具执行失败：{error!r}"
            print(f"    执行 {call['name']} {call['args']} 得到：{content}")
            results.append({"id": call["id"], "content": content})
```

`try` 里的代码出错时会跳到 `except`，我们把错误信息当作工具结果交回模型。

再运行，程序不崩了，第 2 步会显示 `工具执行失败：KeyError('get_polic')`。

注意：假模型看不懂错误，照样说"可以退款"。真模型通常会改正，但不能指望它一定对，所以退款这类操作要人工确认（下一课做）。

最后把 `get_polic` 改回 `get_policy`。

## 第 8 步：验收

把仓库里本目录的 `test_agent.py` 复制到 `my-agent` 文件夹，运行 `python test_agent.py`（Mac 用 `python3`）。
会先打印一些中间过程，最后应该是 `4/4 通过`。

跑不通时，对照本目录的 `agent.py`（完整版）。

## 用自己的话回答（面试会问）

1. 为什么工具清单要用名字做键？
2. 模型是怎么知道订单是蓝牙耳机的？
3. 第 6 步为什么会一直查订单？

下一课：接真模型，并给退款加人工确认。
