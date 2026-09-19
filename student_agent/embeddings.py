from sentence_transformers import SentenceTransformer


class EmbeddingModel:

    def __init__(self):

        print("Loading Embedding Model...")

        self.model = SentenceTransformer(
            "all-MiniLM-L6-v2"
        )

        print("Embedding Model Loaded Successfully!")

    def embed_text(self, text):

        return self.model.encode(
            text,
            convert_to_numpy=True
        )

    def embed_documents(self, documents):

        return self.model.encode(
            documents,
            convert_to_numpy=True
        )