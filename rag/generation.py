"""Answer generation use case using GPT-4o-mini via LangChain."""

from abc import ABC, abstractmethod

from rag.cache import AnswerCache
from rag.config import RagSettings, load_settings
from rag.logging import log_event
from rag.retry import retry
from rag.retrieval import RetrievalService
from rag.schemas import GenerationResult, RetrievedChunk


SYSTEM_PROMPT = (
    "You are a healthcare RAG assistant. "
    "Rules: "
    "1) Use only provided context. "
    "2) If context is insufficient, explicitly say you do not have enough information. "
    "3) Every factual statement must include citation tags like [1], [2] matching provided context chunks. "
    "4) Do not invent citations. "
    "5) Do not provide diagnosis certainty; recommend licensed clinical validation where appropriate."
)

FEW_SHOT_EXAMPLES = (
    "Example 1\n"
    "Question: What is the recommended dosage?\n"
    "Context: [1] The guideline states 10mg once daily for adults.\n"
    "Answer: The recommended adult dosage is 10mg once daily [1].\n\n"
    "Example 2\n"
    "Question: Is this safe during pregnancy?\n"
    "Context: [1] Safety in pregnancy has not been established.\n"
    "Answer: I do not have enough evidence to confirm safety during pregnancy; the source states safety has not been established [1]."
)


class LLMProvider(ABC):
    @abstractmethod
    def generate(self, prompt: str) -> str:
        raise NotImplementedError


class OpenAILLMProvider(LLMProvider):
    def __init__(self, settings: RagSettings) -> None:
        self._settings = settings
        self._llm = None

    def _chat_model(self):
        if self._llm is None:
            try:
                from langchain_openai import ChatOpenAI
            except ImportError:
                from langchain.chat_models import ChatOpenAI

            self._llm = ChatOpenAI(
                model=self._settings.generation_model,
                temperature=0.1,
                openai_api_key=self._settings.openai_api_key,
            )
        return self._llm

    def generate(self, prompt: str) -> str:
        response = self._chat_model().invoke(prompt)
        return getattr(response, "content", str(response))


class GenerationService:
    def __init__(
        self,
        settings: RagSettings | None = None,
        retrieval_service: RetrievalService | None = None,
        cache: AnswerCache | None = None,
        llm_provider: LLMProvider | None = None,
    ) -> None:
        self._settings = settings or load_settings()
        self._retrieval_service = retrieval_service or RetrievalService(self._settings)
        self._cache = cache or AnswerCache(self._settings)
        self._llm_provider = llm_provider or OpenAILLMProvider(self._settings)

    def generate(self, question: str, top_k: int | None = None) -> GenerationResult:
        retrieval_limit = top_k or self._settings.retrieval_limit
        cache_key = f"{question.strip()}::k={retrieval_limit}"

        cached = self._cache.get(cache_key)
        if cached:
            sources = [RetrievedChunk(**source) for source in cached.get("sources", [])]
            log_event("rag.generation.cache_hit", question_length=len(question))
            return GenerationResult(answer=cached["answer"], sources=sources, cached=True)

        sources = self._retrieval_service.retrieve(question, limit=retrieval_limit)
        context = "\n\n".join(
            f"[{index + 1}] source={source.source or 'unknown'} chunk={source.chunk_id} confidence={source.confidence:.3f}\n{source.text}"
            for index, source in enumerate(sources)
        )
        prompt = (
            f"{SYSTEM_PROMPT}\n\n"
            f"{FEW_SHOT_EXAMPLES}\n\n"
            f"Context:\n{context or 'No context found.'}\n\n"
            f"Question:\n{question.strip()}"
        )
        answer = retry(
            "rag.generate_answer",
            self._settings.retry_attempts,
            self._settings.retry_backoff_seconds,
            lambda: self._llm_provider.generate(prompt),
        )
        result = GenerationResult(answer=answer, sources=sources)
        self._cache.set(
            cache_key,
            {
                "answer": result.answer,
                "sources": [source.__dict__ for source in result.sources],
            },
        )
        log_event("rag.generation.completed", sources=len(sources), answer_length=len(answer))
        return result


def generate_answer(question: str, contexts: list[RetrievedChunk] | None = None) -> str:
    """Stable function entry point for future Spring Boot integration."""
    if contexts is not None:
        context = "\n\n".join(chunk.text for chunk in contexts)
        return GenerationService().generate(f"{question.strip()}\n\nContext:\n{context}").answer
    return GenerationService().generate(question).answer
