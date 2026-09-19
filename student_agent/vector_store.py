import faiss
import numpy as np


class VectorStore:

    def __init__(self):

        self.index = None

        self.documents = []

        self.sources = []

    # =====================================
    # BUILD FAISS INDEX
    # =====================================

    def build_index(self, embeddings, documents, source_name=None):

        if embeddings is None or len(embeddings) == 0:
            return

        embeddings = np.asarray(
            embeddings,
            dtype=np.float32
        )

        dimension = embeddings.shape[1]

        # Create FAISS index if it doesn't exist
        if self.index is None:

            self.index = faiss.IndexFlatL2(
                dimension
            )

        # Add embeddings
        self.index.add(
            embeddings
        )

        # Store document chunks
        self.documents.extend(
            documents
        )

        # Store PDF source for every chunk
        if source_name is None:

            source_name = "Unknown"

        self.sources.extend(
            [source_name] * len(documents)
        )

    # =====================================
    # SEARCH SIMILAR CHUNKS
    # =====================================

    def search(self, query_embedding, top_k=5):

        if self.index is None:

            return []

        if len(self.documents) == 0:

            return []

        query_embedding = np.asarray(
            query_embedding,
            dtype=np.float32
        )

        # Search more chunks internally.
        # This gives us a better chance of finding
        # relevant information from different PDFs.
        search_k = min(
            max(top_k * 3, 10),
            len(self.documents)
        )

        distances, indices = self.index.search(

            query_embedding.reshape(1, -1),

            search_k

        )

        results = []

        for distance, idx in zip(
            distances[0],
            indices[0]
        ):

            if idx < 0:
                continue

            if idx >= len(self.documents):
                continue

            results.append({

                "source": self.sources[idx],

                "text": self.documents[idx],

                "distance": float(distance)

            })

        # =====================================
        # RANK RESULTS
        # =====================================

        results.sort(
            key=lambda x: x["distance"]
        )

        # =====================================
        # REMOVE DUPLICATE CHUNKS
        # =====================================

        unique_results = []

        seen = set()

        for result in results:

            key = (
                result["source"],
                result["text"]
            )

            if key in seen:
                continue

            seen.add(key)

            unique_results.append(
                result
            )

        # Return requested number of results
        return unique_results[:top_k]

    # =====================================
    # SEARCH BY SOURCE
    # =====================================

    def get_sources(self):

        return list(
            dict.fromkeys(
                self.sources
            )
        )

    # =====================================
    # TOTAL CHUNKS
    # =====================================

    def total_chunks(self):

        return len(
            self.documents
        )

    # =====================================
    # TOTAL PDFs
    # =====================================

    def total_sources(self):

        return len(
            set(self.sources)
        )

    # =====================================
    # CLEAR INDEX
    # =====================================

    def clear(self):

        self.index = None

        self.documents = []

        self.sources = []