"""Core RAG Engine: Retrieve from Qdrant -> Assemble Context -> Generate via Gemini -> Log to MongoDB."""

import re
from typing import Any
from google import genai

from config import settings
from embeddings.embedder import generate_embedding
from stores.registry import get_history_store, get_vector_store
from stores.sql_reader import LiveSQLReader

MIN_RELEVANCE_SCORE = 0.15
ARABIC_RE = re.compile(r"[\u0600-\u06FF]")


class RAGEngine:
    """Retrieval-Augmented Generation orchestrator."""

    def __init__(self, sql_reader: LiveSQLReader | None = None) -> None:
        self.gemini_client = genai.Client(api_key=settings.GEMINI_API_KEY)
        self.model_name = settings.GEMINI_MODEL
        self.vector_store = get_vector_store()
        self.history_store = get_history_store()
        self.sql_reader = sql_reader or LiveSQLReader()

    def _to_search_query(self, query: str) -> str:
        """Translate non-English (e.g. Arabic) queries to English for all-MiniLM-L6-v2 retrieval."""
        if not ARABIC_RE.search(query):
            return query
        try:
            resp = self.gemini_client.models.generate_content(
                model=self.model_name,
                contents=(
                    "Translate the following Arabic question into concise English search keywords, "
                    "preserving all person names, company names, and proper nouns accurately. "
                    "Return ONLY the English keywords/question, nothing else.\n\n"
                    f"Question: {query}"
                ),
            )
            translated = (resp.text or "").strip()
            return translated or query
        except Exception:
            return query

    def retrieve(
        self,
        query: str,
        sector: str | None = None,
        top_k: int = 8,
        visitor_id: str | None = None,
    ) -> tuple[list[dict[str, Any]], str]:
        """Embed the (English-normalized) query and retrieve top-k matching chunks."""
        search_query = self._to_search_query(query)
        query_vector = generate_embedding(search_query)
        hits = self.vector_store.search(
            query_vector=query_vector,
            sector_filter=sector,
            top_k=top_k,
            visitor_id=visitor_id,
        )
        return hits, search_query

    def build_prompt(
        self,
        query: str,
        retrieved_chunks: list[dict[str, Any]],
        history: list[dict[str, Any]] | None = None,
    ) -> str:
        """Assemble grounded prompt with system rules, recent chat history, and retrieved context."""
        context_lines = []
        for idx, chunk in enumerate(retrieved_chunks, start=1):
            item_id = chunk.get("item_id") or f"CHUNK-{idx}"
            source_file = chunk.get("source_file") or "unknown"
            sector = chunk.get("sector") or "general"
            score = chunk.get("score", 0)
            content = chunk.get("content", "")
            context_lines.append(
                f"[Source {idx} | ID: {item_id} | Sector: {sector} | File: {source_file} | Score: {score}]\n{content}"
            )
        context_block = "\n\n".join(context_lines) if context_lines else "NO RELEVANT CONTEXT FOUND."

        history_lines = []
        for msg in (history or [])[-6:]:
            role = msg.get("role", "user").upper()
            history_lines.append(f"{role}: {msg.get('content', '')}")
        history_block = "\n".join(history_lines) if history_lines else "None"

        lang_rule = {
            "en": "5. Always reply in clear English.",
            "ar": "5. Always reply in natural Arabic.",
        }.get(
            settings.DEFAULT_LANGUAGE,
            "5. Reply in the same language as the user's question (natural Egyptian/standard Arabic if asked in Arabic, or English if asked in English).",
        )

        return (
            f"You are the official {settings.BUSINESS_NAME} Business Assistant.\n"
            "STRICT RULES:\n"
            "1. Answer ONLY using the facts in the RETRIEVED CONTEXT below, synthesizing a helpful and clear response.\n"
            "2. Present the answer in a clean, well-organized format using short paragraphs or bullet points.\n"
            "3. Do NOT include any reference codes, bracketed IDs (like [GS-0353]), or internal technical/code identifiers "
            "in your response — use natural, user-friendly business language.\n"
            "4. Only state that no relevant information was found if the RETRIEVED CONTEXT is completely unrelated to the question.\n"
            f"{lang_rule}\n\n"
            f"RECENT CONVERSATION HISTORY:\n{history_block}\n\n"
            f"RETRIEVED CONTEXT:\n{context_block}\n\n"
            f"USER QUESTION:\n{query}\n\n"
            "ANSWER:"
        )

    def generate_answer(self, prompt: str) -> str:
        """Call Google Gemini Flash-Lite to generate the final grounded response."""
        response = self.gemini_client.models.generate_content(
            model=self.model_name,
            contents=prompt,
        )
        return (response.text or "").strip()

    def _route_mode(self, query: str, requested_mode: str) -> str:
        """Resolve 'auto' mode between 'pdf' and 'database' when LiveSQLReader is enabled."""
        if requested_mode != "auto":
            return requested_mode
        if not self.sql_reader.is_enabled:
            return "pdf"
        schema_preview = self.sql_reader.get_allowed_schema()
        try:
            resp = self.gemini_client.models.generate_content(
                model=self.model_name,
                contents=(
                    "Decide whether this question requires querying the LIVE DATABASE tables below "
                    "(specific records, applicants, counts, rankings, dates) OR static PDF documentation (rules, policies, how-to).\n"
                    "Reply with ONLY one word: database OR pdf.\n\n"
                    f"DATABASE TABLES:\n{schema_preview}\n\nQUESTION: {query}"
                ),
            )
            choice = (resp.text or "").strip().lower()
            return "database" if "database" in choice else "pdf"
        except Exception:
            return "pdf"

    def answer(
        self,
        query: str,
        sector: str = "all",
        session_id: str | None = None,
        top_k: int = 8,
        mode: str = "pdf",
        tenant_id: str | None = None,
        visitor_id: str | None = None,
    ) -> dict[str, Any]:
        """Run the full RAG pipeline (PDF or Live Database) and persist the Q&A turn."""
        sid = self.history_store.create_session(sector=sector, session_id=session_id)
        history = self.history_store.get_session_history(sid, limit=6)
        resolved_mode = self._route_mode(query, mode)

        if resolved_mode == "database":
            if not self.sql_reader.is_enabled:
                answer_text = "Live Database Mode is not enabled on this server."
                sources: list[dict[str, Any]] = []
            else:
                db_res = self.sql_reader.query(
                    question=query,
                    gemini_client=self.gemini_client,
                    model_name=self.model_name,
                    tenant_id=tenant_id,
                )
                rows_text = str(db_res["rows"][:25]) if db_res["rows"] else "NO MATCHING RECORDS."
                db_prompt = (
                    f"You are the official {settings.BUSINESS_NAME} Business Assistant.\n"
                    "Answer the user's question cleanly and clearly based ONLY on the LIVE DATABASE RESULTS below.\n"
                    "Do NOT expose raw SQL queries or internal column/table names unless helpful.\n"
                    "Reply in the same language as the user's question.\n\n"
                    f"DATABASE RESULTS:\n{rows_text}\n\n"
                    f"USER QUESTION:\n{query}\n\nANSWER:"
                )
                answer_text = self.generate_answer(db_prompt)
                sources = [
                    {
                        "item_id": "LIVE_DB",
                        "sector": "database",
                        "source_file": "live_sql_database",
                        "chunk_index": 0,
                        "score": 1.0,
                        "content": f"Rows returned: {len(db_res['rows'])}",
                    }
                ]
        else:
            raw_chunks, search_query = self.retrieve(
                query=query, sector=sector, top_k=top_k, visitor_id=visitor_id
            )
            kw_tokens = {
                w.lower()
                for w in re.findall(r"[a-zA-Z0-9]{3,}", search_query)
                if w.lower() not in {"who", "what", "when", "where", "how", "the", "and", "for", "are", "was"}
            }
            relevant_chunks = [
                c
                for c in raw_chunks
                if float(c.get("score", 0)) >= MIN_RELEVANCE_SCORE
                or any(tok in (c.get("content") or "").lower() for tok in kw_tokens)
            ]
            # In single-PDF Playground mode, always let the LLM inspect the visitor's top chunks if any exist
            if not relevant_chunks and visitor_id and raw_chunks:
                relevant_chunks = raw_chunks[:5]

            if not relevant_chunks:
                answer_text = (
                    "لم يتم العثور على معلومات ذات صلة في القطاع المحدد."
                    if ARABIC_RE.search(query)
                    else "No relevant information was found in the selected sector for your question."
                )
                sources = []
            else:
                prompt = self.build_prompt(query=query, retrieved_chunks=relevant_chunks, history=history)
                answer_text = self.generate_answer(prompt)
                sources = [
                    {
                        "item_id": c.get("item_id"),
                        "sector": c.get("sector"),
                        "source_file": c.get("source_file"),
                        "chunk_index": c.get("chunk_index"),
                        "score": c.get("score"),
                        "content": c.get("content"),
                    }
                    for c in relevant_chunks
                ]

        self.history_store.save_message(session_id=sid, role="user", content=query, sector=sector)
        self.history_store.save_message(
            session_id=sid,
            role="assistant",
            content=answer_text,
            sources=sources,
            sector=sector,
        )

        return {
            "session_id": sid,
            "sector": sector,
            "answer": answer_text,
            "sources": sources,
        }
