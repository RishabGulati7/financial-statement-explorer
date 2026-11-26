from pathlib import Path

import chromadb
from chromadb.api.models.Collection import Collection

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = PROJECT_ROOT / "data" / "chroma_db"
COLLECTION_NAME = "annual_reports"

def get_or_create_collection(
        db_path: Path = DB_PATH,
        collection_name: str = COLLECTION_NAME
) -> Collection:

    client = chromadb.PersistentClient(
        path = str(db_path)
    )

    collection = client.get_or_create_collection(
        name = collection_name,
        embedding_function=None,
        configuration= {
            "hnsw": {
                "space": "cosine"
            }
        }
    )

    return collection

if __name__ == "__main__":

    collection = get_or_create_collection()
    print(f"Collection: {collection.name}")
    print(f"Document count: {collection.count()}")
