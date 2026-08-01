"""
05 - Agent 决策循环

概念：
- Decide 节点根据 context 选择下一个 Action
- Search / Answer 等动作节点执行后可回到 Decide
- 用命名边形成「感知 → 决策 → 行动」闭环
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pocketflow import Flow, Node

# 假搜索引擎：不调用真实网络
FAKE_WEB = {
    "pocket flow": "Pocket Flow 是约 100 行的极简 LLM 编排框架，核心是 Graph + Shared Store。",
    "rag": "RAG = Retrieval Augmented Generation，先检索再生成答案。",
}


class DecideAction(Node):
    def prep(self, shared):
        return shared["query"], shared.get("context", [])

    def exec(self, inputs):
        query, context = inputs
        # 模拟决策：没有上下文就搜索；否则回答
        if not context:
            # 取 query 里更可能命中的关键词
            term = "pocket flow" if "pocket" in query.lower() else query.lower()
            return {"action": "search", "search_term": term}
        return {"action": "answer"}

    def post(self, shared, prep_res, exec_res):
        print(f"[Decide] -> {exec_res['action']}")
        if exec_res["action"] == "search":
            shared["search_term"] = exec_res["search_term"]
        return exec_res["action"]


class SearchWeb(Node):
    def prep(self, shared):
        return shared["search_term"]

    def exec(self, term):
        for key, value in FAKE_WEB.items():
            if key in term or term in key:
                return value
        return f"未找到与 '{term}' 相关的资料。"

    def post(self, shared, prep_res, exec_res):
        shared.setdefault("context", []).append(
            {"term": shared["search_term"], "result": exec_res}
        )
        print(f"[Search] {exec_res}")
        return "decide"  # 搜完回到决策


class DirectAnswer(Node):
    def prep(self, shared):
        return shared["query"], shared.get("context", [])

    def exec(self, inputs):
        query, context = inputs
        evidence = "\n".join(c["result"] for c in context)
        return f"问题：{query}\n依据：{evidence}\n结论：根据检索结果，已给出简明回答。"

    def post(self, shared, prep_res, exec_res):
        shared["answer"] = exec_res
        print("[Answer]\n" + exec_res)


def create_agent_flow():
    decide = DecideAction()
    search = SearchWeb()
    answer = DirectAnswer()

    decide - "search" >> search
    decide - "answer" >> answer
    search - "decide" >> decide

    return Flow(start=decide)


def main():
    shared = {"query": "What is Pocket Flow?"}
    create_agent_flow().run(shared)
    print("\ncontext entries:", len(shared.get("context", [])))


if __name__ == "__main__":
    main()
