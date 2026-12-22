import os
from fastapi import APIRouter, UploadFile, File, HTTPException, Response
from sqlalchemy import select

from app.core.database import SessionLocal
from app.models.db_models import Document, Chunk
from app.rag.pdf_loader import load_pdf
from app.rag.chunker import chunk_pages
from app.rag.embeddings import generate_embeddings
from app.rag.vector_store import VectorStore

router = APIRouter()

UPLOAD_DIR = "data/uploads"
INDEX_PATH = "data/indexes/documind.faiss"

@router.post("/documents")
async def upload_document(file: UploadFile = File(...)):

    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Only PDF files are allowed")

    os.makedirs(UPLOAD_DIR, exist_ok=True)

    file_path = os.path.join(UPLOAD_DIR, os.path.basename(file.filename))

    if os.path.exists(file_path):
        raise HTTPException(409, "File already exists")

    db = SessionLocal()

    try:
        with open(file_path, "wb") as f:
            f.write(await file.read())

        pages = load_pdf(file_path)

        if not pages:
            raise HTTPException(400, "No readable text found in PDF")

        chunks = chunk_pages(pages, file.filename)

        document = Document(
            filename=file.filename,
            status="processing"
        )

        db.add(document)
        db.flush()

        chunk_records = [
            Chunk(
                document_id=document.id,
                page_number=item["page_number"],
                content=item["text"]
            )
            for item in chunks
        ]

        db.add_all(chunk_records)
        db.flush()

        ids = [chunk.id for chunk in chunk_records]
        texts = [chunk.content for chunk in chunk_records]

        embeddings = generate_embeddings(texts)

        if os.path.exists(INDEX_PATH):
            store = VectorStore.load(INDEX_PATH)
        else:
            store = VectorStore()

        store.add(embeddings, ids)
        store.save(INDEX_PATH)

        document.status = "processed"
        db.commit()

        return {
            "message": "PDF uploaded and processed successfully",
            "document_id": document.id,
            "filename": document.filename,
            "pages": len(pages),
            "chunks": len(chunks)
        }

    except Exception:
        db.rollback()

        if os.path.exists(file_path):
            os.remove(file_path)

        raise

    finally:
        db.close()

    
@router.get("/documents")
def list_documents():

    db = SessionLocal()

    try:
        documents = db.scalars(
            select(Document).order_by(Document.id)
        ).all()

        return [
            {
                "id": doc.id,
                "filename": doc.filename,
                "status": doc.status
            }
            for doc in documents
        ]

    finally:
        db.close()



@router.delete("/documents/{document_id}")
def delete_document(document_id: int):

    db = SessionLocal()

    try:
        document = db.get(Document, document_id)

        if not document:
            raise HTTPException(404, "Document not found")

        file_path = os.path.join(UPLOAD_DIR, document.filename)

        chunks = db.scalars(
            select(Chunk).where(
                Chunk.document_id == document_id
            )
        ).all()

        chunk_ids = [chunk.id for chunk in chunks]

        # Remove vectors from FAISS
        if os.path.exists(INDEX_PATH) and chunk_ids:
            store = VectorStore.load(INDEX_PATH)
            store.remove(chunk_ids)
            store.save(INDEX_PATH)

        # Delete chunks explicitly
        for chunk in chunks:
            db.delete(chunk)

        # Delete document record
        db.delete(document)
        db.commit()

        # Delete physical PDF
        if os.path.exists(file_path):
            os.remove(file_path)

        return {
            "message": "Document deleted successfully",
            "document_id": document_id
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()

