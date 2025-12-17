import time
from app.llm import generate_summary 
from app.db import fetch_conversation, finalize_session

async def summarize_session(session_id, start_time):
    events = await fetch_conversation(session_id)

    events.sort(key=lambda e: e.get("created_at") or 0)

    formatted_conversation = []
    for e in events:
        role = "User" if e["event_type"] == "user" else "Assistant"
        formatted_conversation.append(f"{role}: {e['content']}")

    system_prompt = (
        "You are a system that produces conversation summaries.\n"
        "DO NOT respond as a chatbot.\n"
        "DO NOT ask questions.\n"
        "DO NOT address the user.\n\n"
        "Write a third-person summary in past tense.\n"
        "Use 3–6 bullet points.\n"
        "Focus on:\n"
        "- User intents\n"
        "- Key facts mentioned\n"
        "- Topics discussed\n"
        "- Decisions or conclusions\n\n"
        "Conversation:\n"
        + "\n".join(formatted_conversation)
    )

    messages = [{
        "role": "system",
        "content": system_prompt
    }]

    summary_text = await generate_summary(messages)

    duration = int(time.time() - start_time)
    await finalize_session(session_id, summary_text.strip(), duration)