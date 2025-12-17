from fastapi import FastAPI, WebSocket
from app.websocket import session_handler

app = FastAPI()

@app.websocket("/ws/session/{session_id}")
async def websocket_endpoint(ws: WebSocket, session_id: str):
    await session_handler(ws, session_id)