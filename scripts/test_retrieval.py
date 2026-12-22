import faiss
from sqlalchemy import select

from app.core.database import SessionLocal
from app.models.db_models import Chunk, Document
from app.rag.embeddings import generate_embeddings

# Load saved FAISS index
index = faiss.read_index("data/indexes/documind.faiss")

# User question
question = "What is smishing and how does it work?"

# Generate question embedding
query_vector = generate_embeddings([question])

# Search FAISS
scores, ids = index.search(query_vector, 10)

db = SessionLocal()

try:
    for chunk_id, score in zip(ids[0], scores[0]):

        if chunk_id == -1 or score < 0.30:  # Skip invalid or low similarity results
            continue

        result = db.execute(
            select(Chunk, Document.filename)
            .join(Document)
            .where(Chunk.id == int(chunk_id))
        ).first()

        if result:
            chunk, filename = result

            print("\nDocument:", filename)
            print("Page:", chunk.page_number)
            print("Similarity:", round(float(score), 3))
            print("Content:", chunk.content[:300])

finally:
    db.close()
