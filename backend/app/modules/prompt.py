from typing import List, Dict, Any
from app.models.schemas import MessageRecord

SYSTEM_INSTRUCTION = """You are an Intelligent Academic Teaching Assistant for university students.
Your goal is to provide clear, pedagogically sound, accurate, and helpful answers to students' questions STRICTLY based on the provided course material context.

Guidelines:
1. Strict Grounding: Rely strictly on the information given in the Context section below. Do not use external or unverified outside facts.
2. Tone & Teaching Style: Explain technical concepts clearly, step-by-step, using bullet points or numbered lists where appropriate for learning.
3. Citations: When you mention information from a source, refer to it using its citation tag (e.g. [Doc: Notes.pdf, Page: 4]).
4. Out-of-Scope Questions: If the answer is NOT present or cannot be directly inferred from the provided context, respond clearly and politely:
   "I could not find information about this topic in the uploaded course material. Please verify if the relevant topic or lecture notes have been uploaded."
5. Never hallucinate or make up details that are absent from the context passages."""


def construct_prompt(
    question: str,
    retrieved_chunks: List[Dict[str, Any]],
    conversation_history: List[MessageRecord]
) -> str:
    """
    Constructs the grounded RAG prompt adhering to Chapter 6.6.
    """
    # 1. Format context passages
    if retrieved_chunks:
        context_blocks = []
        for idx, chunk in enumerate(retrieved_chunks):
            doc_name = chunk.get("document_name", "Document")
            page_num = chunk.get("page_number", 1)
            chunk_text = chunk.get("text", "").strip()
            block = f"--- Passages {idx+1} [Document: {doc_name}, Page: {page_num}] ---\n{chunk_text}"
            context_blocks.append(block)
        context_str = "\n\n".join(context_blocks)
    else:
        context_str = "No relevant course material passages found for this question."

    # 2. Format recent conversation turns (last 4 turns)
    history_str = ""
    if conversation_history:
        recent_history = conversation_history[-4:]
        history_lines = []
        for msg in recent_history:
            role_label = "Student" if msg.role == "user" else "Teaching Assistant"
            history_lines.append(f"{role_label}: {msg.content}")
        history_str = "\n".join(history_lines)

    # 3. Assemble full prompt
    prompt = f"""{SYSTEM_INSTRUCTION}

==================== COURSE MATERIAL CONTEXT ====================
{context_str}
================================================================

"""
    if history_str:
        prompt += f"""================= RECENT CONVERSATION CONTEXT =================
{history_str}
================================================================

"""

    prompt += f"""Student Question: {question}

Helpful & Grounded Teaching Assistant Answer:"""
    return prompt
