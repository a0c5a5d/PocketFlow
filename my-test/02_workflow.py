"""
02 - Workflow：多个 Node 串成流水线

概念：
- Flow 把节点按 Action（默认 default）串联
- 用 a >> b >> c 表达顺序依赖
- 每个节点只做一件事，结果写入 shared
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pocketflow import Flow, Node


class OutlineNode(Node):
    def prep(self, shared):
        return shared["topic"]

    def exec(self, topic):
        # 模拟 LLM：生成大纲
        return [f"{topic} 简介", f"{topic} 核心要点", f"{topic} 总结"]

    def post(self, shared, prep_res, exec_res):
        shared["outline"] = exec_res
        print("[Outline]", exec_res)


class WriteNode(Node):
    def prep(self, shared):
        return shared["outline"]

    def exec(self, outline):
        return "\n".join(f"- {item}：相关内容……" for item in outline)

    def post(self, shared, prep_res, exec_res):
        shared["draft"] = exec_res
        print("[Draft]\n" + exec_res)


class PolishNode(Node):
    def prep(self, shared):
        return shared["draft"]

    def exec(self, draft):
        return draft + "\n\n（已润色）"

    def post(self, shared, prep_res, exec_res):
        shared["final"] = exec_res
        print("[Final]\n" + exec_res)


def create_writing_flow():
    outline = OutlineNode()
    write = WriteNode()
    polish = PolishNode()
    outline >> write >> polish
    return Flow(start=outline)


def main():
    shared = {"topic": "Pocket Flow"}
    create_writing_flow().run(shared)
    print("\n最终文章长度:", len(shared["final"]))


if __name__ == "__main__":
    main()
