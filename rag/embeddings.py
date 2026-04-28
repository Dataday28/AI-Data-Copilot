from langchain_community.embeddings import HuggingFaceEmbeddings


def get_embeddings():
    return HuggingFaceEmbeddings(
        model_name="BAAI/bge-m3",
        model_kwargs={
            "device": "cpu"  # cambia a "cuda" si tienes GPU
        },
        encode_kwargs={
            "normalize_embeddings": True
        }
    )