import json
from app.config import supabase
from langchain.agents.tools import tool
from pydantic import BaseModel, Field
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv

load_dotenv()

llm = ChatOpenAI(model="gpt-3.5-turbo")

class FetchInternalDataInput(BaseModel):
    query: str = Field(default=None, description="A user query to be used as a search term for retrieving older session data.")

async def extract_keyword(user_query: str):
    prompt = f"""
    Extract a search keyword or phrase from the user's question: {user_query}\n
    that can be used to search the past conversation for related messages.\n
    Strictly return only the search keyword or phrase along with main participating entities, nothing else.\n
    For eg: If the user asks 'What did I spend on groceries?', return 'spend on groceries'.
    If the user asks 'How far is Hungary from Germany?', return 'distance of Hungary from Germany'.
    """
    response = await llm.ainvoke(prompt)
    return response.content if hasattr(response, "content") else str(response)
    
@tool(
    args_schema=FetchInternalDataInput,
    description=(
        "Extract a search keyword or phrase from the user's question "
        "and search the past conversation for related messages. "
        "The query must reflect the user's intent."
    )
)
async def fetch_internal_data(query: str) -> str:
    """
    Fetches insights from past session events stored in Supabase.
    """
    search_term = await extract_keyword(query) if query else query.lower().strip()
    response = (
        supabase
        .table("session_events")
        .select("event_type, content, created_at")
        .ilike("content", f"%{search_term}%")
        .order("created_at", desc=True)
        .limit(5)
        .execute()
    )

    return json.dumps({
        "query": search_term,
        "matches": response.data or [],
        "count": len(response.data) if response.data else 0,
        "source": "session_events"
    })