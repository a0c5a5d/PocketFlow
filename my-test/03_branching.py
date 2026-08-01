"""
03 - 分支与循环

概念：
- post() 返回不同 Action 字符串
- node - "action" >> next_node 定义命名边
- 可以形成循环（revise >> review）
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pocketflow import Flow, Node


class ReviewExpense(Node):
    def prep(self, shared):
        return shared["amount"], shared.get("revision_count", 0)

    def exec(self, inputs):
        amount, revision_count = inputs
        # 模拟审批规则
        if amount > 1000 and revision_count == 0:
            return "needs_revision"
        if amount > 5000:
            return "rejected"
        return "approved"

    def post(self, shared, prep_res, exec_res):
        print(f"[Review] amount={shared['amount']} -> {exec_res}")
        return exec_res


class ReviseReport(Node):
    def post(self, shared, prep_res, exec_res):
        shared["revision_count"] = shared.get("revision_count", 0) + 1
        # 修订后金额下降，便于再次通过
        shared["amount"] = min(shared["amount"], 800)
        print(f"[Revise] new amount={shared['amount']}")
        return "default"


class ProcessPayment(Node):
    def post(self, shared, prep_res, exec_res):
        shared["status"] = "paid"
        print("[Payment] 已支付")
        return "default"


class Finish(Node):
    def prep(self, shared):
        return shared.get("status", "rejected")

    def exec(self, status):
        return status

    def post(self, shared, prep_res, exec_res):
        if exec_res != "paid":
            shared["status"] = "rejected"
        print(f"[Finish] status={shared['status']}")


def create_approval_flow():
    review = ReviewExpense()
    revise = ReviseReport()
    payment = ProcessPayment()
    finish = Finish()

    review - "approved" >> payment
    review - "needs_revision" >> revise
    review - "rejected" >> finish
    revise >> review
    payment >> finish

    return Flow(start=review)


def main():
    shared = {"amount": 1500, "revision_count": 0}
    create_approval_flow().run(shared)
    print("shared =", shared)


if __name__ == "__main__":
    main()
