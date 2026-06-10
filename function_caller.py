"""意图识别 + 参数提取（正则优先）"""
import re


def detect_tool(query: str) -> str | None:
    """关键词匹配，判断应该调哪个工具。没匹配到返回 None，走 RAG。"""
    from tools import TOOLS
    for name, meta in TOOLS.items():
        for kw in meta["keywords"]:
            if kw in query:
                return name
    return None


def extract_params(query: str, tool_name: str) -> dict:
    """正则提取工具参数"""

    if tool_name == "generate_questions":
        count = re.search(r'(\d+)\s*(道|个|条)', query)
        topic = re.search(r'(python|深度学习|机器学习|NLP|CV|算法|CNN|RNN|GAN|Transformer|BERT)', query, re.I)
        return {
            "count": int(count.group(1)) if count else 3,
            "topic": topic.group(1) if topic else ""
        }

    if tool_name == "count_knowledge":
        topic = re.search(r'(python|深度学习|机器学习|NLP|CV|算法|CNN|RNN|GAN|Transformer|BERT)', query, re.I)
        return {"topic": topic.group(1) if topic else ""}

    return {}


def execute_tool(tool_name: str, params: dict) -> str:
    """执行工具并返回结果"""
    from tools import TOOLS
    return TOOLS[tool_name]["func"](**params)
