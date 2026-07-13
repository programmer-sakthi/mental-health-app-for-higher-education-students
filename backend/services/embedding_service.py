from sentence_transformers import SentenceTransformer

_model = None

def get_embedding_model():
    global _model
    if _model is None:
        # Load lightweight and fast local sentence embedding model (~90MB)
        _model = SentenceTransformer("all-MiniLM-L6-v2")
    return _model

def get_embedding(text: str) -> list[float]:
    model = get_embedding_model()
    # Normalize newline characters
    clean_text = text.replace("\n", " ").strip()
    embedding = model.encode(clean_text)
    return embedding.tolist()
