import faiss
import numpy as np
import os


class VectorStore:

    def __init__(self, dimension=384):
        base_index = faiss.IndexFlatIP(dimension)
        self.index = faiss.IndexIDMap2(base_index)

    def add(self, embeddings, ids):
        embeddings = np.asarray(embeddings, dtype="float32")
        ids = np.asarray(ids, dtype="int64")
        self.index.add_with_ids(embeddings, ids)

    def search(self, query_embedding, top_k=5):
        query_embedding = np.asarray(
            query_embedding, dtype="float32"
        ).reshape(1, -1)

        scores, ids = self.index.search(query_embedding, top_k)
        return scores[0], ids[0]

    def remove(self, ids):
        ids = np.asarray(ids, dtype="int64")
        if len(ids) > 0:
            self.index.remove_ids(ids)

    def save(self, path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        faiss.write_index(self.index, path)

    @classmethod
    def load(cls, path):
        store = cls()
        store.index = faiss.read_index(path)
        return store
