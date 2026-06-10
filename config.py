"""配置 — 所有可调参数集中在这里"""
from pathlib import Path

# 模型
LLM_MODEL = "deepseek-r1:1.5b"
EMBED_MODEL = "nomic-embed-text"

# 文档分块
CHUNK_SIZE = 400
CHUNK_OVERLAP = 80

# 检索
SEARCH_K = 3

# 路径
BASE_DIR = Path(__file__).parent
KNOWLEDGE_FILE = BASE_DIR / "knowledge.txt"
CHROMA_DIR = BASE_DIR / "chroma_db"
