from typing import List
from app.models.schemas import MessageRecord
from app.database.db import get_conversation_history, save_message, clear_conversation_history


class ConversationMemory:
    def __init__(self, max_turns: int = 6):
        self.max_turns = max_turns

    def get_context_history(self, session_id: str) -> List[MessageRecord]:
        """
        Retrieves recent conversation messages for the session, up to max_turns.
        """
        if not session_id:
            return []
        history = get_conversation_history(session_id)
        return history[-self.max_turns:]

    def record_turn(self, session_id: str, role: str, content: str, sources=None):
        """
        Records a message turn into persistent storage.
        """
        if session_id:
            save_message(session_id, role, content, sources)

    def clear(self, session_id: str):
        """
        Clears the session history.
        """
        if session_id:
            clear_conversation_history(session_id)


_memory_instance = None


def get_memory() -> ConversationMemory:
    global _memory_instance
    if _memory_instance is None:
        _memory_instance = ConversationMemory()
    return _memory_instance
