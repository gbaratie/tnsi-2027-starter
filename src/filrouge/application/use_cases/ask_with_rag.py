from filrouge.application.ports.embedding import EmbeddingPort
from filrouge.application.ports.text_generator import TextGeneratorPort
from filrouge.application.ports.vector_store import VectorStorePort
from filrouge.domain.retrieval import RagReply, RagSource

ABSTENTION_MESSAGE = "Je ne dispose pas de preuve suffisante dans le corpus pour répondre."

class AskWithRag:
    def __init__(
        self,
        embedding: EmbeddingPort,
        vector_store: VectorStorePort,
        text_generator: TextGeneratorPort,
        *,
        min_score: float = 0.15,
        max_sources: int = 3,
    ) -> None:
        self._embedding = embedding
        self._vector_store = vector_store
        self._text_generator = text_generator
        self._min_score = min_score
        self._max_sources = max_sources

    def execute(self, question: str) -> RagReply:
        vector = self._embedding.embed([question])[0]               # R : chercher
        retrieved = self._vector_store.search(
            vector, limit=self._max_sources, min_score=self._min_score,
            embedding_model=self._embedding.model_name)
        if not retrieved:                                           # abstention
            return RagReply(answer=ABSTENTION_MESSAGE, sources=(), is_abstention=True)
        sources = tuple(RagSource(r.chunk.id, r.chunk.source_name, r.chunk.text, r.score)
                        for r in retrieved)
        context = "\n\n".join(f"[SOURCE {i} — {s.source_name}]\n{s.passage}"
                              for i, s in enumerate(sources, start=1))     # A : augmenter
        prompt = ("Réponds uniquement à partir des sources ci-dessous. "
                  "Cite-les sous la forme [SOURCE n].\n\n"
                  f"Question : {question}\n\n{context}")
        reply = self._text_generator.generate_reply(prompt)          # G : générer
        return RagReply(answer=reply.text, sources=sources, is_abstention=False)