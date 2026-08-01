"""
04 - Batch Map-Reduce

概念：
- BatchNode.prep 返回可迭代列表
- BatchNode.exec 对每个 item 执行一次（Map）
- post 收到 exec_res_list，做聚合（Reduce）
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pocketflow import BatchNode, Flow, Node


class ScoreResumes(BatchNode):
    def prep(self, shared):
        # Map：拆成一份份简历
        return list(shared["resumes"].items())

    def exec(self, item):
        name, text = item
        # 模拟评分：关键词越多分越高
        keywords = ["python", "llm", "agent", "rag"]
        score = sum(1 for k in keywords if k in text.lower())
        return name, score

    def post(self, shared, prep_res, exec_res_list):
        shared["scores"] = dict(exec_res_list)
        print("[Map] scores =", shared["scores"])
        return "default"


class RankCandidates(Node):
    def prep(self, shared):
        return shared["scores"]

    def exec(self, scores):
        # Reduce：排序并选出合格者
        ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        qualified = [name for name, score in ranked if score >= 2]
        return {"ranked": ranked, "qualified": qualified}

    def post(self, shared, prep_res, exec_res):
        shared["result"] = exec_res
        print("[Reduce] ranked =", exec_res["ranked"])
        print("[Reduce] qualified =", exec_res["qualified"])


def create_map_reduce_flow():
    score = ScoreResumes()
    rank = RankCandidates()
    score >> rank
    return Flow(start=score)


def main():
    shared = {
        "resumes": {
            "Alice": "Python developer with RAG experience",
            "Bob": "Java backend engineer",
            "Carol": "LLM agent builder using Python",
        }
    }
    create_map_reduce_flow().run(shared)
    print("final result =", shared["result"])


if __name__ == "__main__":
    main()
