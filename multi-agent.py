# mini_multi_agent.py
from typing import List, Dict

# 用最简单的 dict 当“消息”
Message = Dict[str, str]  # {"sender": "...", "to": "...", "content": "..."}

# —— 两个小 Agent ——
def writer(inbox: List[Message]) -> List[Message]:
    """写手：看到用户的需求，就写一个答案草稿给校对。"""
    out: List[Message] = []
    for m in inbox:
        if m["to"] == "Writer":
            need = m["content"]  # 用户需求
            draft = f"草稿：{need} 的三点说明：1) 定义 2) 步骤 3) 示例。"
            out.append({"sender": "Writer", "to": "Checker", "content": draft})
    return out

def checker(inbox: List[Message]) -> List[Message]:
    """校对：如果草稿里没'总结'二字，就退回让补一个总结；有就宣布完成。"""
    out: List[Message] = []
    for m in inbox:
        if m["to"] == "Checker":
            text = m["content"]
            if "总结：" not in text:
                out.append({"sender": "Checker", "to": "Writer", "content": "请补一句总结：总结：一句话概括。"})
            else:
                out.append({"sender": "Checker", "to": "All", "content": "OK，完成。"})
    return out

# —— 一个极简“调度器”：轮流把消息发给对应的人 ——
def run(task: str):
    inbox: List[Message] = [{"sender": "User", "to": "Writer", "content": task}]
    history: List[Message] = []

    for _ in range(10):  # 最多 10 轮，防止死循环
        history.extend(inbox)
        # 把收件箱按收件人分给两个 Agent 处理
        writer_out = writer(inbox)
        checker_out = checker(inbox)
        # Writer 可能会收到“请补总结”，它需要把草稿补上再回给 Checker
        fix_out: List[Message] = []
        for m in inbox:
            if m["to"] == "Writer" and "请补一句总结" in m["content"]:
                # 这里是“补总结”的逻辑（最简单的拼接）
                last_draft = "草稿：多智能体最小实现。1)消息 2)Agent 3)循环。"
                fixed = last_draft + " 总结：就是小函数用消息配合。"
                fix_out.append({"sender": "Writer", "to": "Checker", "content": fixed})

        inbox = writer_out + checker_out + fix_out

        # 如果有人说完成，就停
        if any(m["content"].startswith("OK，完成") for m in inbox):
            history.extend(inbox)
            break

    return history

if __name__ == "__main__":
    msgs = run("解释如何不用框架做多智能体")
    for m in msgs:
        print(f"[{m['sender']} -> {m['to']}] {m['content']}")