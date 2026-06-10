"""两个工具：随机出题 + 知识点计数"""

# 全局知识库（启动时注入）
_knowledge_chunks = []


def init_knowledge(chunks: list):
    global _knowledge_chunks
    _knowledge_chunks = chunks


# ── 工具 1：随机出题 ──────────────────────────────
def generate_questions(topic: str = "", count: int = 3):
    """从知识库随机抽取指定数量的题目"""
    candidates = _knowledge_chunks
    if topic:
        candidates = [c for c in _knowledge_chunks if topic.lower() in c.page_content.lower()]
    selected = candidates[:min(count, len(candidates))]
    lines = [f"📝 为你抽取 {len(selected)} 道题：\n"]
    for i, doc in enumerate(selected, 1):
        lines.append(f"【{i}】{doc.page_content[:200]}...")
    return "\n".join(lines)


# ── 工具 2：知识点计数 ────────────────────────────
def count_knowledge(topic: str = ""):
    """统计知识库中某个主题的知识点数量"""
    if not topic:
        return f"知识库共 {len(_knowledge_chunks)} 条知识点"
    count = sum(1 for c in _knowledge_chunks if topic.lower() in c.page_content.lower())
    return f"关于「{topic}」的知识点共 {count} 条"


# ── 工具注册表 ────────────────────────────────────
TOOLS = {
    "generate_questions": {
        "func": generate_questions,
        "keywords": ["出题", "来几道", "题目", "抽题", "随机", "给我", "问题"],
        "params": ["topic", "count"]
    },
    "count_knowledge": {
        "func": count_knowledge,
        "keywords": ["多少条", "几条", "统计", "数量", "count", "有几个"],
        "params": ["topic"]
    }
}
