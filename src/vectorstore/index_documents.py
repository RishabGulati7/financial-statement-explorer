import hashlib
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings

from src.vectorstore.collection import get_or_create_collection

def index_documents(
        chunks: list[Document],
        embedding_model: Embeddings,
        company: str,
        year: int,
        source_file: str,
        batch_size: int = 32
) -> None:

    collection = get_or_create_collection()

    for start in range(0, len(chunks), batch_size):

        batch = chunks[start:start+batch_size]
        texts = [chunk.page_content for chunk in batch]

        vectors = embedding_model.embed_documents(texts)

        ids = []
        metadatas = []

        for i, chunk in enumerate(batch):
            
            chunk_idx = start + i
            
            raw_id = (
                f"{company}:{year}:"
                f"{source_file}:{chunk_idx}"
            )
            chunk_id = hashlib.sha256(
                raw_id.encode()
                ).hexdigest()
            ids.append(chunk_id)

            metadata = {
                "company":company,
                "year": year,
                "source_file": source_file,
                "chunk_index": chunk_idx
            }
            metadatas.append(metadata)

        collection.upsert(
            ids = ids,
            documents=texts,
            embeddings=vectors,
            metadatas = metadatas
        )

    print(f"Indexed {len(chunks)} chunks")
    print(f"Total documents: {collection.count()}")


if __name__ == "__main__":

    from pathlib import Path
    from src.models.embeddings import get_embedding_model
    from src.ingestion.semantic_chunker import generate_chunks

    embedding_model = get_embedding_model()
    print("Loaded Embedding Model")
    
    markdown_file_path = str(Path(__file__).resolve().parents[2] / "data/markdown/2024_Apple.md")

    print("Generating Chunks..")
    chunks = generate_chunks(
        markdown_file_path= markdown_file_path,
        embeddings=embedding_model 
    )
    print(f"Generated {len(chunks)} chunks\n")
    print("Indexing Documents..")
    index_documents(
        chunks=chunks[:5],
        embedding_model = embedding_model,
        company = "Apple",
        year = 2025,
        source_file = "2024_Apple.pdf"
    )
