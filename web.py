"""FastAPI 应用 — REST + SSE流式 + WebSocket 三通道"""
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from pathlib import Path

from rag_pipeline import load_and_split, build_vectorstore, create_rag_chain
from function_caller import detect_tool, extract_params, execute_tool
from tools import init_knowledge
from config import KNOWLEDGE_FILE

app = FastAPI(title="面试题库 RAG")

# ── 初始化（启动时执行一次） ──
print("初始化中...")
chunks = load_and_split(KNOWLEDGE_FILE)
vs = build_vectorstore(chunks)
chain = create_rag_chain(vs)
init_knowledge(chunks)
print(f"就绪！知识库 {len(chunks)} 个文档块。http://localhost:8000\n")


# ═══════════════════════════════════════════════════
#  Pydantic 模型
# ═══════════════════════════════════════════════════

class QueryRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=500)

class QueryResponse(BaseModel):
    question: str
    answer: str
    status: str   # "rag" | "function_call"


# ═══════════════════════════════════════════════════
#  REST：普通问答（第2步 + 第3步 Function Calling）
# ═══════════════════════════════════════════════════

@app.post("/api/query", response_model=QueryResponse)
async def query(req: QueryRequest):
    # ① 判断是否调工具
    tool_name = detect_tool(req.question)
    if tool_name:
        params = extract_params(req.question, tool_name)
        answer = execute_tool(tool_name, params)
        return QueryResponse(question=req.question, answer=answer, status="function_call")

    # ② 走 RAG
    answer = chain.invoke(req.question)
    return QueryResponse(question=req.question, answer=answer, status="rag")


# ═══════════════════════════════════════════════════
#  SSE：流式输出（第4步）
# ═══════════════════════════════════════════════════

@app.get("/api/query/stream")
async def query_stream(q: str):
    """流式端点：答案一个字一个字蹦出来"""
    async def generate():
        async for chunk in chain.astream(q):
            yield f"data: {chunk}\n\n"
        yield "data: [DONE]\n\n"
    return StreamingResponse(generate(), media_type="text/event-stream")


# ═══════════════════════════════════════════════════
#  WebSocket：双向通信（第5步）
# ═══════════════════════════════════════════════════

@app.websocket("/api/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_json()
            msg_type = data.get("type", "query")

            if msg_type == "query":
                async for chunk in chain.astream(data["question"]):
                    await websocket.send_json({"type": "chunk", "data": chunk})
                await websocket.send_json({"type": "done"})

            elif msg_type == "generate_questions":
                result = execute_tool("generate_questions", {
                    "topic": data.get("topic", ""),
                    "count": data.get("count", 3)
                })
                await websocket.send_json({"type": "result", "data": result})

            elif msg_type == "count_knowledge":
                result = execute_tool("count_knowledge", {
                    "topic": data.get("topic", "")
                })
                await websocket.send_json({"type": "result", "data": result})

    except WebSocketDisconnect:
        print("客户端断开 WebSocket 连接")


# ═══════════════════════════════════════════════════
#  健康检查 + 静态文件
# ═══════════════════════════════════════════════════

@app.get("/api/health")
async def health():
    return {"status": "ok"}

app.mount("/", StaticFiles(directory="static", html=True), name="static")
