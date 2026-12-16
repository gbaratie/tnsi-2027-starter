from filrouge.adapters.deterministic_embedding import DeterministicEmbedding
from filrouge.adapters.in_memory_vector_store import InMemoryVectorStore
from filrouge.application.use_cases.ask_with_rag import AskWithRag
from filrouge.application.use_cases.ingest_documents import IngestDocuments
from filrouge.domain.chat import ChatReply
from filrouge.domain.retrieval import Document


class SpyGenerator:  # faux TextGeneratorPort : compte les appels
    calls = 0

    def generate_reply(self, message: str) -> ChatReply:
        self.calls += 1
        return ChatReply(text=message)


def test_abstains_without_calling_the_model() -> None:
    embedding, store, spy = DeterministicEmbedding(), InMemoryVectorStore(), SpyGenerator()
    doc = Document("amina", "Amina Sol", "Amina Sol joue de la trompette.", "v1")
    IngestDocuments(embedding, store).execute([doc])

    reply = AskWithRag(embedding, store, spy).execute("Combien coûte un abonnement ?")

    assert reply.is_abstention and reply.sources == ()
    assert spy.calls == 0