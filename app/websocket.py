import time
from fastapi import WebSocket
from app.db import create_session, log_event
from app.llm import stream_llm
from app.post_session import summarize_session
from uuid import uuid4

async def session_handler(websocket: WebSocket, session_id: str):
    await websocket.accept()
    start_time = time.time()
    
    session_id = str(uuid4())
    await create_session(session_id=session_id, user_id="demo-user")
    
    messages = [
    {
            "role": "system",
            "content": (
                "You are an AI assistant with access to a tool called `fetch_internal_data`.\n\n"
                "Rules:\n"
                "1. Call fetch_internal_data ONLY when:"
                "- The user explicitly asks about past messages, previous conversations, or stored information"
                "- The question contains phrases like: did I, did we, do you remember, earlier, last time, previous, recall, verify, confirm"
                "2. DO NOT call fetch_internal_data for:"
                "- General knowledge questions"
                "- Geography, history, science, or factual queries"
                "- Questions that can be answered without recalling past conversation"
                "3. Extract a precise search phrase from the user's question and pass it as the `query` argument.\n"
                "   - Example: 'How much did I spend?' → query='spent'\n"
                "   - Example: 'What groceries did I buy?' → query='grocery'\n"
                "4. Do NOT call the tool with empty or irrelevant arguments.\n"
                "5. Stream responses back to the user, integrating tool results naturally into the conversation.\n"
                "6. Maintain conversation context across multiple turns."
                "7. If fetch_internal_data returns no matches:"
                "- Do NOT say “there is no record” if the information exists in the current conversation"
                "- Prefer acknowledging user-provided information from the current turn"
                "- Treat the tool as incomplete memory, not ground truth"
                "8. If the user provides new factual information about themselves, acknowledge and store it."
                "Do NOT call fetch_internal_data for confirmation."
            )
        }
    ]
    
    try:
        while True:
            user_message = await websocket.receive_text()
            await log_event(session_id, "user", user_message)
        
            messages.append({"role": "user", "content": user_message})
            
            ai_response = ""
            
            async def on_token(token):
                nonlocal ai_response
                ai_response += token
                await websocket.send_text(token)
                
            await stream_llm(messages, on_token)
            
            messages.append({"role": "assistant", "content": ai_response})
            await log_event(session_id, "ai", ai_response)
            
    except:
        await summarize_session(session_id, start_time)
            