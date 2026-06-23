from __future__ import annotations

import asyncio
import json
import os
from typing import Any, Dict, List, Optional

import numpy as np

from core.hybrid_brain import HybridBrain
from core.redis_bus import MessageBus
from core.utils import logger


class SelfLearningEngine:

    """U21: Self-Learning Engine (RAG scaffold).

    Runtime-safe behavior:
    - If heavy deps (faiss, sentence-transformers) are missing, it degrades to simple keyword retrieval.
    - Listens on MessageBus channel: learn_command

    Commands:
    - learn_url: {"url": "..."}
    - learn_text: {"text": "...", "source": "manual"}
    - ask: {"question": "..."}
    """

    def __init__(self) -> None:
        self.bus = MessageBus()
        self.brain = HybridBrain()

        self.index_path = "knowledge_base.index"
        self.docs_path = "knowledge_docs.json"

        # Optional heavy deps
        self._faiss = None
        self._embedder = None
        self._use_vectors = False

        # Simple fallback store
        self.documents: List[Dict[str, str]] = []

        # Attempt vector setup
        self._init_vector_store()
        self._load()

    def _init_vector_store(self) -> None:
        try:
            import faiss  # type: ignore
            from sentence_transformers import SentenceTransformer  # type: ignore

            self._faiss = faiss
            # Small/fast model
            self._embedder = SentenceTransformer("all-MiniLM-L6-v2")
            # Dimension from embedder
            dim = int(getattr(self._embedder, "get_sentence_embedding_dimension", lambda: 384)())
            self._dim = dim
            self._use_vectors = True
        except Exception as exc:  # pragma: no cover
            logger.warning("U21: vector deps unavailable; using keyword fallback: %s", exc)
            self._use_vectors = False
            self._faiss = None
            self._embedder = None

    def _load(self) -> None:
        if os.path.exists(self.docs_path):
            try:
                with open(self.docs_path, "r", encoding="utf-8") as f:
                    self.documents = json.load(f)
            except Exception:
                self.documents = []

        if self._use_vectors and os.path.exists(self.index_path):
            try:
                self.index = self._faiss.read_index(self.index_path)
            except Exception:
                self.index = self._faiss.IndexFlatL2(self._dim)
        elif self._use_vectors:
            self.index = self._faiss.IndexFlatL2(self._dim)

    def _save(self) -> None:
        if self._use_vectors:
            try:
                self._faiss.write_index(self.index, self.index_path)
            except Exception:
                pass
        try:
            with open(self.docs_path, "w", encoding="utf-8") as f:
                json.dump(self.documents, f, ensure_ascii=False)
        except Exception:
            pass

    def _chunk_text(self, text: str, chunk_size: int = 800) -> List[str]:
        import re

        sentences = re.split(r"(?<=[.!?])\s+", text.strip())
        chunks: List[str] = []
        current = ""
        for sent in sentences:
            if not sent:
                continue
            if len(current) + len(sent) + 1 <= chunk_size:
                current = (current + " " + sent).strip()
            else:
                if current:
                    chunks.append(current)
                current = sent
        if current:
            chunks.append(current)
        return chunks

    def _add_to_store(self, text: str, source: str) -> None:
        self.documents.append({"text": text, "source": source})

        if self._use_vectors:
            # embedder returns numpy array
            emb = self._embedder.encode([text])[0]
            vec = np.array([emb], dtype=np.float32)
            self.index.add(vec)

    async def learn_from_text(self, text: str, source: str = "manual") -> str:
        text = (text or "").strip()
        if not text:
            return "learn_text failed: empty text"
        chunks = self._chunk_text(text)
        for ch in chunks:
            self._add_to_store(ch, source)
        self._save()
        return f"Learned {len(chunks)} chunks."

    async def learn_from_url(self, url: str) -> str:
        # Minimal URL learning: downloads HTML and extracts text.
        try:
            import aiohttp
            from bs4 import BeautifulSoup  # type: ignore

            async with aiohttp.ClientSession() as session:
                async with session.get(url, timeout=30) as resp:
                    html = await resp.text()

            soup = BeautifulSoup(html, "html.parser")
            text = soup.get_text(separator=" ")
            return await self.learn_from_text(text, source=str(url))
        except Exception as exc:
            return f"Learning error: {exc}"

    async def query_knowledge(self, question: str, k: int = 3) -> str:
        question = (question or "").strip()
        if not self.documents:
            return "No knowledge yet. Please teach me something first."

        if self._use_vectors:
            q_emb = self._embedder.encode([question])[0]
            q_vec = np.array([q_emb], dtype=np.float32)
            distances, indices = self.index.search(q_vec, min(k, len(self.documents)))
            hits = []
            for idx in indices[0]:
                if 0 <= idx < len(self.documents):
                    hits.append(self.documents[int(idx)]["text"][:600])
            context = "\n".join(hits)
        else:
            # Keyword fallback: rank docs by overlap
            q_tokens = set(question.lower().split())
            scored = []
            for i, doc in enumerate(self.documents):
                dt = doc["text"].lower()
                score = sum(1 for t in q_tokens if t in dt)
                scored.append((score, i))
            scored.sort(reverse=True)
            top = scored[: max(1, min(k, len(scored)))]
            context = "\n".join(self.documents[i]["text"][:600] for _score, i in top)

        prompt = (
            "Based on the following knowledge snippets, answer the question. "
            "If info is missing, say you are not sure.\n\n"
            f"Knowledge:\n{context}\n\nQuestion: {question}"
        )
        return await self.brain.think(prompt)

    async def handle_command(self, action: str, params: Dict[str, Any]) -> str:
        action = (action or "").strip()
        p = params or {}

        # U21 power actions via execute()/context (safe heavy deps + fallback)
        # Contract: /api/command routes learn/recall -> action: learn|recall, params in MessageBus payload.
        if action == "learn":
            question = str(p.get("question", "")).strip()
            answer = str(p.get("answer", "")).strip()
            if not answer:
                return "U21 learn: missing answer"
            # store as a single chunk; keep it simple and robust
            await self.learn_from_text(answer, source="learn_command")
            # optionally store question too
            if question:
                await self.learn_from_text(question, source="learn_command:question")
            return "U21: learned"

        if action == "recall":
            question = str(p.get("question", "")).strip()
            k = int(p.get("k", 3))
            if not question:
                return "U21 recall: missing question"
            return await self.query_knowledge(question, k=k)

        if action == "learn_url":
            return await self.learn_from_url(str(p.get("url", "")))
        if action == "learn_text":
            return await self.learn_from_text(str(p.get("text", "")), source=str(p.get("source", "manual")))
        if action == "ask":
            return await self.query_knowledge(str(p.get("question", "")), k=int(p.get("k", 3)))

        return "Unknown learning command."


UNIT_CLASS = SelfLearningEngine

# U21 power actions via execute()/context (safe heavy deps + fallback)
# Contract: channel learn_command uses payload {action: learn|recall, params: {...}}
# The existing run_forever() already routes to learner.handle_command(action, params).


class _U21UnitAdapter:
    name = "u21_self_learning"
    domain = "research"
    enabled = True

    def __init__(self, _config: Dict[str, Any] | None = None) -> None:
        self._engine = SelfLearningEngine()

    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "unit": self.name,
            "domain": self.domain,
            "status": "ready",
            "safe_mode": bool(context.get("safe_mode", True)),
            "timestamp": context.get("timestamp_iso"),
            "details": {"note": "U21 runtime unit adapter; use learn_command via MessageBus."},
        }


async def run_forever() -> None:

    learner = SelfLearningEngine()

    async def command_handler(data: Dict[str, Any]) -> None:
        action = data.get("action")
        params = data.get("params") or {}
        if not action:
            return
        try:
            result = await learner.handle_command(str(action), dict(params))
        except Exception as exc:
            logger.exception("U21: command failed: %s", exc)
            result = f"U21: Error: {exc}"
        await learner.bus.publish("speak", {"text": result})
        logger.info("U21: %s done.", action)

    await learner.bus.subscribe("learn_command", command_handler)
    while True:  # pragma: no cover
        await asyncio.sleep(3600)

