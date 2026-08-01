"""
01 - 最简单的 Node

概念：
- Node 三步：prep（读 shared）→ exec（计算）→ post（写 shared）
- Shared Store 是节点间通信的数据契约
"""

import sys
from pathlib import Path

# 允许直接从仓库根目录导入本地 pocketflow
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pocketflow import Node


class GreetNode(Node):
    def prep(self, shared):
        return shared.get("name", "World")

    def exec(self, name):
        return f"Hello, {name}!"

    def post(self, shared, prep_res, exec_res):
        shared["greeting"] = exec_res
        print(f"[GreetNode] {exec_res}")


def main():
    shared = {"name": "Pocket Flow"}
    GreetNode().run(shared)
    print("shared =", shared)


if __name__ == "__main__":
    main()
