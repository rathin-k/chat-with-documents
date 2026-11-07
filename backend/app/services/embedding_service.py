from sentence_transformers import SentenceTransformer

model = SentenceTransformer(
    "all-MiniLM-L6-v2",
    cache_folder="/app/model_cache"
)

def generate_embeddings(chunks: list[str]):

    embeddings = model.encode(
        chunks,
        convert_to_numpy=True
    )

    return embeddings
