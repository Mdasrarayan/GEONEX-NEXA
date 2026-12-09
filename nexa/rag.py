
from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer


# Project folders
BASE_DIR = Path(__file__).resolve().parent.parent
KB_DIR = BASE_DIR / "knowledge_base"
DB_DIR = BASE_DIR / "data" / "chroma_db"

# Embedding model
MODEL_NAME = "all-MiniLM-L6-v2"


class NEXARAG:

    def __init__(self):

        print("Loading NEXA embedding model...")

        self.model = SentenceTransformer(MODEL_NAME)

        self.client = chromadb.PersistentClient(
            path=str(DB_DIR)
        )

        self.collection = self.client.get_or_create_collection(
            name="nexa_knowledge",
            metadata={"hnsw:space": "cosine"}
        )

    def load_documents(self):

        documents = []
        ids = []
        metadatas = []

        for file_path in KB_DIR.glob("*.txt"):

            content = file_path.read_text(
                encoding="utf-8"
            ).strip()

            if not content:
                continue

            documents.append(content)
            ids.append(file_path.stem)

            metadatas.append({
                "source": file_path.name
            })

        if not documents:
            raise ValueError(
                "No knowledge documents found."
            )

        embeddings = self.model.encode(
            documents
        ).tolist()

        self.collection.upsert(
            ids=ids,
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas
        )

        return len(documents)

    def search(self, question, top_k=2):

        question_embedding = self.model.encode(
            [question]
        ).tolist()

        results = self.collection.query(
            query_embeddings=question_embedding,
            n_results=min(
                top_k,
                self.collection.count()
            )
        )

        matches = []

        if results["documents"]:

            for index, document in enumerate(
                results["documents"][0]
            ):

                metadata = results["metadatas"][0][index]

                matches.append({
                    "content": document,
                    "source": metadata["source"]
                })

        return matches
