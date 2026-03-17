import json
from pathlib import Path

import faiss
import numpy as np

from app.config import settings


class VectorStore:
    def __init__(self) -> None:
        self.index_path = Path(settings.vector_dir) / "index.faiss"
        self.meta_path = Path(settings.vector_dir) / "meta.json"
        self.dimension = settings.embedding_dim
        self.index = faiss.IndexFlatL2(self.dimension)
        self.meta: list[dict] = []
        self._load()

    def _load(self) -> None:
        if self.index_path.exists():
            self.index = faiss.read_index(str(self.index_path))
        if self.meta_path.exists():
            self.meta = json.loads(self.meta_path.read_text())

    def _save(self) -> None:
        faiss.write_index(self.index, str(self.index_path))
        self.meta_path.write_text(json.dumps(self.meta, ensure_ascii=False, indent=2))

    def add(self, vectors: list[list[float]], metadata: list[dict]) -> None:
        if not vectors:
            return
        array = np.array(vectors, dtype="float32")
        self.index.add(array)
        self.meta.extend(metadata)
        self._save()

    def search(self, vector: list[float], top_k: int = 3) -> list[dict]:
        if self.index.ntotal == 0:
            return []
        array = np.array([vector], dtype="float32")
        distances, indices = self.index.search(array, top_k)
        results = []
        for distance, index in zip(distances[0], indices[0], strict=True):
            if index < 0 or index >= len(self.meta):
                continue
            item = dict(self.meta[index])
            item["score"] = float(distance)
            results.append(item)
        return results


vector_store = VectorStore()
