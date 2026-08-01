"""
06 - 重试 / Fallback + 嵌套 Flow

概念：
- Node(max_retries=N) 在 exec 失败时自动重试
- exec_fallback 在重试耗尽后提供兜底结果
- Flow 本身也是 Node，可嵌套组成更大流水线
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pocketflow import Flow, Node


class FlakyFetch(Node):
    """前两次失败，第三次成功；若仍失败则走 fallback。"""

    def __init__(self, fail_times=2, **kwargs):
        super().__init__(**kwargs)
        self.fail_times = fail_times
        self.attempts = 0

    def prep(self, shared):
        return shared["url"]

    def exec(self, url):
        self.attempts += 1
        print(f"[Fetch] attempt={self.attempts} cur_retry={self.cur_retry}")
        if self.attempts <= self.fail_times:
            raise RuntimeError("临时网络错误")
        return f"内容来自 {url}"

    def exec_fallback(self, prep_res, exc):
        print(f"[Fetch] fallback after error: {exc}")
        return f"（缓存）{prep_res}"

    def post(self, shared, prep_res, exec_res):
        shared["raw"] = exec_res
        return "default"


class Summarize(Node):
    def prep(self, shared):
        return shared["raw"]

    def exec(self, raw):
        return f"摘要：{raw[:40]}..."

    def post(self, shared, prep_res, exec_res):
        shared["summary"] = exec_res
        print("[Summarize]", exec_res)


class Publish(Node):
    def prep(self, shared):
        return shared["summary"]

    def exec(self, summary):
        return f"[已发布] {summary}"

    def post(self, shared, prep_res, exec_res):
        shared["published"] = exec_res
        print(exec_res)


def create_ingest_flow():
    """子 Flow：抓取 → 摘要"""
    fetch = FlakyFetch(fail_times=2, max_retries=3, wait=0)
    summarize = Summarize()
    fetch >> summarize
    return Flow(start=fetch)


def create_pipeline():
    """父 Flow：嵌套 ingest，再发布"""
    ingest = create_ingest_flow()
    publish = Publish()
    ingest >> publish
    return Flow(start=ingest)


def main():
    shared = {"url": "https://example.com/article"}
    create_pipeline().run(shared)
    print("\nshared keys:", sorted(shared.keys()))
    print("published =", shared.get("published"))


if __name__ == "__main__":
    main()
