import hashlib
import math

import httpx

from app.config import settings


class EmbeddingService:
    def embed_text(self, text: str) -> list[float]:
        return self._local_embed(text)

    def _local_embed(self, text: str) -> list[float]:
        dims = settings.embedding_dim
        vector = [0.0] * dims
        for token in text.lower().split():
            digest = hashlib.sha256(token.encode("utf-8")).digest()
            for idx in range(0, min(len(digest), dims)):
                vector[idx] += digest[idx] / 255.0
        norm = math.sqrt(sum(value * value for value in vector)) or 1.0
        return [value / norm for value in vector]


class ChatCompletionService:
    async def answer(self, question: str, context_blocks: list[str]) -> str:
        if settings.llm_provider == "openai" and settings.openai_api_key:
            return await self._openai_answer(question, context_blocks)
        if not context_blocks:
            return "I could not find enough grounded evidence in the uploaded documents to answer safely."
        summary = "\n".join(f"- {block[:220].strip()}" for block in context_blocks[:3])
        return (
            "Based on the retrieved internal documents, here is a grounded answer:\n"
            f"{summary}\n\n"
            "Recommended next step: review the cited passages for the exact operational details."
        )

    async def _openai_answer(self, question: str, context_blocks: list[str]) -> str:
        payload = {
            "model": settings.openai_chat_model,
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "Answer only from the provided context. If the context is insufficient, say so clearly."
                    ),
                },
                {
                    "role": "user",
                    "content": f"Question: {question}\n\nContext:\n" + "\n\n".join(context_blocks),
                },
            ],
        }
        headers = {"Authorization": f"Bearer {settings.openai_api_key}"}
        async with httpx.AsyncClient(timeout=30.0, base_url=settings.openai_base_url) as client:
            response = await client.post("/chat/completions", json=payload, headers=headers)
            response.raise_for_status()
            data = response.json()
            return data["choices"][0]["message"]["content"]


embedding_service = EmbeddingService()
chat_completion_service = ChatCompletionService()
