from sqlalchemy import select

from app.core.database import SessionLocal
from app.models.db_models import Chunk
from app.rag.embeddings import generate_embeddings
from app.rag.vector_store import VectorStore

db = SessionLocal()

try:
    chunks = db.scalars(select(Chunk).order_by(Chunk.id)).all()

    texts = [chunk.content for chunk in chunks]
    ids = [chunk.id for chunk in chunks]

    embeddings = generate_embeddings(texts)

    store = VectorStore()
    store.add(embeddings, ids)
    store.save("data/indexes/documind.faiss")

    print("FAISS index created successfully!")
    print("Total vectors:", len(ids))

finally:
    db.close()
