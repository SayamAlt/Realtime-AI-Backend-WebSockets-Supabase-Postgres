from app.config import supabase
from datetime import datetime

async def create_session(session_id, user_id):
    supabase.table("sessions").insert({
        "session_id": session_id,
        "user_id": user_id,
        "start_time": datetime.now().isoformat()
    }).execute()
    
async def log_event(session_id, event_type, content):
    supabase.table("session_events").insert({
        "session_id": session_id,
        "event_type": event_type,
        "content": content
    }).execute()
    
async def fetch_conversation(session_id):
    response = supabase.table("session_events") \
        .select("event_type, content, created_at") \
        .eq("session_id", session_id) \
        .in_("event_type", ["user", "ai"]) \
        .order("created_at") \
        .execute()
    return response.data

async def finalize_session(session_id, summary, duration):
    supabase.table("sessions").update({
        "session_id": session_id,
        "summary": summary,
        "duration_seconds": duration,
    }).eq("session_id", session_id).execute()