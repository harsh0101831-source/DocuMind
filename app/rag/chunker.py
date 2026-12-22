from langchain_text_splitters import RecursiveCharacterTextSplitter

def chunk_pages(pages, document_name):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=150
    )

    chunks = []

    for page in pages:
        page_chunks = splitter.split_text(page["text"])

        for chunk in page_chunks:
            chunks.append({
                "document_name": document_name,
                "page_number": page["page_number"],
                "text": chunk
            })

    return chunks
