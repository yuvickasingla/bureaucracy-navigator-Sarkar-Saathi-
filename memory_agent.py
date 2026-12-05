import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

def get_llm():
    return ChatGroq(
        api_key=os.getenv("GROQ_API_KEY"),
        model_name="llama-3.3-70b-versatile",
        temperature=0.2
    )

class MemoryAgent:
    """
    Conversational agent with full memory of:
    1. The last certificate search result (context)
    2. Full chat history of this session
    3. User's profile (name, state)
    """

    def __init__(self, user_name: str = "User", user_state: str = ""):
        self.llm          = get_llm()
        self.user_name    = user_name
        self.user_state   = user_state
        self.context      = {}       # last search result
        self.history      = []       # list of {role, content}

    # ── Set context from last search ─────────────────────────────
    def set_context(self, intent: dict, guide: str, urls: dict, friction: str = ""):
        self.context = {
            "certificate": intent.get("certificate", ""),
            "state":       intent.get("state", ""),
            "district":    intent.get("district", ""),
            "category":    intent.get("category", ""),
            "guide":       guide,
            "friction":    friction,
            "official_url":    urls.get("official_url", ""),
            "seva_kendra_url": urls.get("seva_kendra_url", ""),
            "timeline":    urls.get("timeline", ""),
            "fee":         urls.get("fee", ""),
        }

    # ── Main chat function ────────────────────────────────────────
    def chat(self, user_message: str) -> str:
        llm = get_llm()

        # Build context block
        ctx = ""
        if self.context:
            ctx = f"""
=== SEARCH CONTEXT (what the user previously looked up) ===
Certificate  : {self.context['certificate']}
State        : {self.context['state']}
District     : {self.context['district']}
Category     : {self.context['category']}
Official URL : {self.context['official_url']}
Seva Kendra  : {self.context['seva_kendra_url']}
Timeline     : {self.context['timeline']}
Fee          : {self.context['fee']}

Full Guide:
{self.context['guide']}

Common Problems:
{self.context['friction']}
=== END CONTEXT ===
"""

        # Build history block (last 8 messages = 4 turns)
        hist = ""
        for msg in self.history[-8:]:
            role = self.user_name if msg["role"] == "user" else "Sarkar Saathi"
            hist += f"{role}: {msg['content']}\n\n"

        prompt = f"""You are Sarkar Saathi, a friendly and expert Indian Government Services assistant.
You are talking to {self.user_name} who lives in {self.user_state or self.context.get('state','India')}.

{ctx}

=== CONVERSATION HISTORY ===
{hist}
=== END HISTORY ===

{self.user_name}'s new question: {user_message}

INSTRUCTIONS:
- Answer based on the search context above — be SPECIFIC not generic
- If they say "step 3" or "that document" or "the office" — refer to the guide above
- If they ask "what if I don't have X document" — give a real practical answer
- If they ask about delays or rejection — refer to their specific certificate process
- If they ask about their legal rights — cite RTI Act 2005 or Right to Service Act
- Keep answers concise but complete
- Use bullet points for lists
- If you genuinely don't know — say so honestly, don't make up facts
- Always be warm and helpful like a knowledgeable friend
- End with a helpful follow-up suggestion if relevant

Answer:"""

        response = llm.invoke(prompt)
        answer   = response.content.strip()

        # Save to history
        self.history.append({"role": "user",      "content": user_message})
        self.history.append({"role": "assistant", "content": answer})

        return answer

    # ── Utility ───────────────────────────────────────────────────
    def get_history(self) -> list:
        return self.history

    def set_history(self, history: list):
        """Restore history from saved data."""
        self.history = history

    def clear(self):
        self.history = []
        self.context = {}

    def get_session_key(self) -> str:
        """Unique key for this search session (for saving)."""
        return f"{self.context.get('certificate','unknown')}_{self.context.get('state','unknown')}".replace(" ", "_").lower()

