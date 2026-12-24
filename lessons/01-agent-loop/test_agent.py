"""第 1 课自测。在本目录运行：python3 test_agent.py（Windows 用 python）"""
import copy
import sys

from agent import TOOLS, fake_model, run_agent

QUESTION = "订单 A100 能退款吗？"


def recording(model, calls):
    """包一层模型：记下每次传给模型的 messages，并防止测试死循环。"""
    def wrapped(messages):
        calls.append(copy.deepcopy(messages))
        if len(calls) > 20:
            raise AssertionError("模型被调用了 20 多次还没停。检查：工具结果追加了吗？max_steps 生效了吗？")
        return model(messages)
    return wrapped


def run_fake(calls):
    """用假模型跑一遍；步数用完时给出排查提示。"""
    try:
        return run_agent(recording(fake_model, calls), TOOLS, QUESTION)
    except NotImplementedError:
        raise
    except RuntimeError as error:
        raise AssertionError(f"步数用完还没有最终回答。工具结果追加进 messages 了吗？（{error}）")


def test_full_run():
    """能跑通，最终回答用到了两个工具的结果"""
    answer = run_fake([])
    assert isinstance(answer, str), f"run_agent 应该返回文字，实际返回 {answer!r}"
    assert "蓝牙耳机" in answer, f"回答里没有订单信息：{answer!r}"
    assert "7 天" in answer, f"回答里没有政策信息：{answer!r}"


def test_message_order():
    """模型回复和工具结果都按顺序记进了 messages"""
    calls = []
    run_fake(calls)
    roles = [m["role"] for m in calls[-1]]
    assert roles == ["user", "assistant", "tool", "assistant", "tool"], (
        f"最后一次调用模型时，messages 里的角色顺序是 {roles}")


def test_two_tools_in_one_reply():
    """一次回复要两个工具时，结果放在同一条消息里"""
    def model(messages):
        if messages[-1]["role"] == "user":
            return {"role": "assistant", "text": "", "tool_calls": [
                {"id": "x", "name": "get_order", "args": {"order_id": "A100"}},
                {"id": "y", "name": "get_policy", "args": {"topic": "退款"}},
            ]}
        return {"role": "assistant", "text": "好了", "tool_calls": []}

    calls = []
    run_agent(recording(model, calls), TOOLS, "查一下")
    last = calls[-1][-1]
    assert last["role"] == "tool" and [r["id"] for r in last["results"]] == ["x", "y"], (
        f"两个结果应该在同一条 tool 消息里，id 和调用一一对应。现在最后一条是：{last}")


def test_max_steps():
    """模型一直要工具时，到 max_steps 就停下"""
    def stubborn(messages):
        return {"role": "assistant", "text": "", "tool_calls": [
            {"id": "again", "name": "get_order", "args": {"order_id": "A100"}}]}

    calls = []
    try:
        run_agent(recording(stubborn, calls), TOOLS, "查一下", max_steps=3)
    except NotImplementedError:
        raise
    except RuntimeError:
        assert len(calls) == 3, f"max_steps=3 时应该正好调用模型 3 次，实际 {len(calls)} 次"
    else:
        raise AssertionError("超过 max_steps 应该 raise RuntimeError")


if __name__ == "__main__":
    tests = [test_full_run, test_message_order, test_two_tools_in_one_reply, test_max_steps]
    failed = 0
    for test in tests:
        try:
            test()
        except NotImplementedError:
            print("还没开始写：打开 agent.py，完成 run_agent 里的 TODO。")
            sys.exit(1)
        except Exception as error:
            failed += 1
            print(f"[失败] {test.__doc__}\n       {type(error).__name__}: {error}")
        else:
            print(f"[通过] {test.__doc__}")
    print(f"\n{len(tests) - failed}/{len(tests)} 通过")
    sys.exit(1 if failed else 0)
