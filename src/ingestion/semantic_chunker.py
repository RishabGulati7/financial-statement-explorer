from pathlib import Path
from langchain_core.documents import Document
from langchain_experimental.text_splitter import SemanticChunker

from dotenv import load_dotenv
load_dotenv()


def read_markdown(markdown_file_path: str) -> str:

    return Path(markdown_file_path).read_text(encoding="utf-8")

def generate_chunks(
        markdown_file_path:str,
        embeddings
) -> list[Document]:

    markdown_data = read_markdown(markdown_file_path)
    
    splitter  = SemanticChunker(
        embeddings=embeddings,
        breakpoint_threshold_type="percentile"
    )

    return splitter.create_documents([markdown_data])


if __name__ == "__main__":

    from langchain_huggingface import HuggingFaceEmbeddings

    embeddings = HuggingFaceEmbeddings(
        model_name="BAAI/bge-base-en-v1.5",
        cache_folder=str(Path(__file__).resolve().parents[2] / ".models"),
        model_kwargs={"device":"cpu"},
        encode_kwargs={"normalize_embeddings": True}
    )
    print("Loaded Embedding Model")

    markdown_file_path = str(Path(__file__).resolve().parents[2] / "data/markdown/2024_Apple.md")

    print("Generating Chunks..")
    chunks = generate_chunks(
        markdown_file_path= markdown_file_path,
        embeddings=embeddings 
    )
    print(f"Generated {len(chunks)} chunks\n")

    for idx, chunk in enumerate(chunks[:3]):
        print("="*80)
        print(f"Chunk {idx+1}")
        print("="*80)
        print(f"Total length of chunks: {len(chunk.page_content)}")
        print(chunk.page_content[:1000])
        print()