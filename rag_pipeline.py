"""RAG 管道：加载分块 → 向量库 → RAG 链"""
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings, ChatOllama
from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough, RunnableLambda
from config import *


# ── 1. 加载 + 分块 ─────────────────────────────────
def load_and_split(filepath):
    print("--- 开始分块 ---")
    docs = TextLoader(str(filepath), encoding="utf-8").load()
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", "。", "；", "，", " ", ""]
    )
    return splitter.split_documents(docs)


# ── 2. 建向量库 ────────────────────────────────────
def build_vectorstore(chunks):
    print("--- 开始建向量库 ---")
    embeddings = OllamaEmbeddings(model=EMBED_MODEL)
    vectorstore = Chroma(
        persist_directory=str(CHROMA_DIR),
        embedding_function=embeddings
    )
    vectorstore.add_documents(chunks)
    return vectorstore


# ── 3. 搭 RAG 链 ───────────────────────────────────
def create_rag_chain(vectorstore):
    print("--- 搭 RAG 链 ---")
    retriever = vectorstore.as_retriever(search_kwargs={"k": SEARCH_K})
    llm = ChatOllama(model=LLM_MODEL, temperature=0.3)

    prompt = ChatPromptTemplate.from_messages([
        ("system", "你是面试辅导助手，基于以下参考资料回答问题：\n\n{context}"),
        ("human", "{question}")
    ])

    def fmt(docs):
        return "\n\n".join(f"[{i + 1}] {d.page_content}" for i, d in enumerate(docs))

    chain = (
        {"context": retriever | RunnableLambda(fmt),
         "question": RunnablePassthrough()}
        | prompt
        | llm
        | StrOutputParser()
    )
    return chain
