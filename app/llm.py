from langchain_openai import ChatOpenAI
import os
from dotenv import load_dotenv
from app.tools import fetch_internal_data
from langchain_core.messages import AIMessageChunk, HumanMessage

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

llm = ChatOpenAI(api_key=OPENAI_API_KEY, temperature=0.5, streaming=True)
summary_llm = ChatOpenAI(api_key=OPENAI_API_KEY, temperature=0.5, streaming=False)

llm_with_tools = llm.bind_tools([fetch_internal_data])

async def generate_summary(messages):
    response = await summary_llm.ainvoke(messages)
    return response.content

async def fetch_user_query(messages):
    for msg in reversed(messages):
        if isinstance(msg, dict) and msg.get("role") == "user":
            return msg["content"]
    return None

async def stream_llm(messages, on_token):
    async for chunk in llm_with_tools.astream(messages):
        # Stream normal tokens
        if chunk.content:
            await on_token(chunk.content)

        # Tool call detected
        if isinstance(chunk, AIMessageChunk) and chunk.tool_calls:
            # Process tool calls
            for call in chunk.tool_calls:
                tool_id = call.get("id")
                
                if not tool_id:  # skip invalid tool calls
                    print("⚠ Skipping tool call with missing id")
                    continue
                
                print("🛠 Tool called:", call["name"])
                print("🆔 Tool call ID:", call["id"])
                print("📥 Tool args:", call["args"])
                
                last_user_query = await fetch_user_query(messages)
                
                if not last_user_query:
                    print("⚠ Skipping tool call without user query")
                    continue
                
                # Execute tool
                result = await fetch_internal_data.ainvoke({"query": last_user_query})
                
                # Append result to messages
                messages.append({"role": "assistant", "content": f"Context: {result}"})
                
                print("📤 Tool result:", result)
                
            return await stream_llm(messages, on_token)