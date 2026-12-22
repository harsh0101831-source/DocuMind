import faiss
from sqlalchemy import select

from app.core.database import SessionLocal
from app.models.db_models import Chunk, Document
from app.rag.embeddings import generate_embeddings
from app.rag.llm import generate_answer


# Load FAISS index
index = faiss.read_index("data/indexes/documind.faiss")

SIMILARITY_THRESHOLD = 0.30


def ask_question(question):

    # 1. Convert question into embedding
    query_vector = generate_embeddings([question])

    # 2. Search FAISS for top 20 chunks
    scores, ids = index.search(query_vector, 20)

    db = SessionLocal()

    try:
        context_parts = []
        sources = []

        # 3. Filter and retrieve matching chunks
        for chunk_id, score in zip(ids[0], scores[0]):

            if chunk_id == -1 or score < SIMILARITY_THRESHOLD:
                continue

            result = db.execute(
                select(Chunk, Document.filename)
                .join(Document)
                .where(Chunk.id == int(chunk_id))
            ).first()

            if not result:
                continue

            chunk, filename = result

            source = {
                "document": filename,
                "page": chunk.page_number
            }

            sources.append(source)

            context_parts.append(
                f"[Source: {filename}, Page: {chunk.page_number}]\n"
                f"{chunk.content}"
            )

            if len(context_parts) == 5:
                break

        # 4. Refuse if no relevant chunks found
        if not context_parts:
            return {
                "answer": "The uploaded documents do not contain sufficient information to answer this question.",
                "sources": []
            }

        # 5. Send retrieved context to Gemini
        context = "\n\n".join(context_parts)

        answer = generate_answer(question, context)

        # 6. Return answer and citations
        return {
            "answer": answer,
            "sources": sources
        }

    finally:
        db.close()
