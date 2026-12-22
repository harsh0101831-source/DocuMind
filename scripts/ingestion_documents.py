from sqlalchemy import select

from app.core.database import SessionLocal
from app.models.db_models import Document, Chunk
from app.rag.pdf_loader import load_pdf
from app.rag.chunker import chunk_pages


files = ["sample1.pdf", "sample2.pdf"]

db = SessionLocal()

try:
    for filename in files:

        # Avoid inserting the same document twice
        existing = db.scalar(
            select(Document).where(Document.filename == filename)
        )

        if existing:
            print(f"{filename} already exists. Skipping.")
            continue

        # Extract PDF text
        pages = load_pdf(f"data/uploads/{filename}")

        # Split text into chunks
        chunks = chunk_pages(pages, filename)

        # Save document
        document = Document(
            filename=filename,
            status="processed"
        )

        db.add(document)
        db.flush()

        # Save chunks with their document ID
        for item in chunks:
            db.add(Chunk(
                document_id=document.id,
                page_number=item["page_number"],
                content=item["text"]
            ))

        db.commit()

        print(f"\n{filename} saved successfully!")
        print("Pages:", len(pages))
        print("Chunks:", len(chunks))
        print("Document ID:", document.id)

except Exception:
    db.rollback()
    raise

finally:
    db.close()
