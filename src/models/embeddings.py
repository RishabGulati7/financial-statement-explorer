from functools import lru_cache
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.embeddings import Embeddings


MODEL_NAME = "BAAI/bge-base-en-v1.5"

@lru_cache(maxsize=1)
def get_embedding_model() -> Embeddings:

    embedding_model = HuggingFaceEmbeddings(
        model_name = MODEL_NAME,
        model_kwargs = {
            "device":"cpu"
            },
        encode_kwargs = {
            "normalize_embeddings": True,
            "batch_size": 32
            }
    )

    return embedding_model


