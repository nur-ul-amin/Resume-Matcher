# pyrefly: ignore [missing-import]
from sentence_transformers import SentenceTransformer

# Load the model once to keep it in memory
model = SentenceTransformer('all-MiniLM-L6-v2')

def get_embedding(text: str) -> list[float]:
    """Generates an embedding for a single string."""
    # The model returns a numpy array, we convert it to a python list of floats for Qdrant
    vector = model.encode(text)
    return vector.tolist()

def get_embeddings(texts: list[str]) -> list[list[float]]:
    """Generates embeddings for a list of strings."""
    vectors = model.encode(texts)
    return vectors.tolist()
