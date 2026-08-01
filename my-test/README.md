# Pocket Flow 学习示例（从简单到复杂）

本目录用纯 Python 演示 Pocket Flow 核心概念，**不依赖任何 LLM API**，可直接运行。

## 运行方式

在仓库根目录执行：

```bash
python my-test/01_hello_node.py
python my-test/02_workflow.py
python my-test/03_branching.py
python my-test/04_batch_map_reduce.py
python my-test/05_agent_loop.py
python my-test/06_retry_and_nested_flow.py
```

## 示例递进

| 文件 | 难度 | 概念 |
|------|------|------|
| `01_hello_node.py` | ★☆☆☆☆ | 单个 Node：`prep → exec → post` + Shared Store |
| `02_workflow.py` | ★★☆☆☆ | Flow 顺序编排：大纲 → 写作 → 润色 |
| `03_branching.py` | ★★★☆☆ | Action 分支与循环：审批流 |
| `04_batch_map_reduce.py` | ★★★☆☆ | BatchNode Map + Reduce 聚合 |
| `05_agent_loop.py` | ★★★★☆ | Agent 模式：Decide → Search/Answer 循环 |
| `06_retry_and_nested_flow.py` | ★★★★★ | 重试/Fallback + 嵌套 Flow |

## 建议阅读顺序

先跑通 `01`，观察 `shared` 如何被写入；再顺着编号往上，每一步只多一个概念。
