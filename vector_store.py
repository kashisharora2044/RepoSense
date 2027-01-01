import faiss
from sentence_transformers import SentenceTransformer

# Loaded once when the app starts (downloaded on the first run)
model = SentenceTransformer("all-MiniLM-L6-v2")


def embed(texts):
    """Turn a list of texts into vectors of length 1."""
    return model.encode(texts, normalize_embeddings=True, convert_to_numpy=True)


def build_index(chunks):
    """Create a FAISS index holding one vector per chunk."""
    # Adding the path helps questions that mention a file or folder
    vectors = embed([f"{c['path']}\n{c['text']}" for c in chunks])
    index = faiss.IndexFlatIP(vectors.shape[1])  # IP = inner product
    index.add(vectors)
    return index


def search(index, chunks, question, k=5):
    """Return the k chunks most similar to the question."""
    k = min(k, len(chunks))
    _, positions = index.search(embed([question]), k)
    return [chunks[i] for i in positions[0]]
