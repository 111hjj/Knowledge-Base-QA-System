import os
import pickle
import faiss
import numpy as np
from typing import List, Dict, Any, Optional, Tuple
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain.docstore.document import Document
from langchain.text_splitter import RecursiveCharacterTextSplitter


class VectorStoreManager:

    def __init__(self):
        self.vector_store_path = os.getenv('VECTOR_STORE_PATH', './faiss_index')
        self.bm25_index_path = os.path.join(self.vector_store_path, 'bm25_index.pkl')
        os.makedirs(self.vector_store_path, exist_ok=True)
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=50,
            separators=["\n\n", "\n", "。", "！", "？", "，", " ", ""]
        )

        from langchain_community.embeddings import FakeEmbeddings
        self.embeddings = FakeEmbeddings(size=1536)

        self.bm25_index = None
        self.bm25_corpus = []
        self._vector_store = None
        self._load_bm25_index()

    def _has_valid_index(self):
        index_file = os.path.join(self.vector_store_path, 'index.faiss')
        pkl_file = os.path.join(self.vector_store_path, 'index.pkl')
        return os.path.exists(index_file) and os.path.exists(pkl_file)

    def add_document(self, file_path):
        if self.embeddings is None:
            return False

        if not os.path.exists(file_path):
            return False

        file_ext = os.path.splitext(file_path)[1].lower()

        processor = None

        if file_ext == '.pdf':
            from .document_processors.document_processor import PDFProcessor
            processor = PDFProcessor()
        elif file_ext == '.docx':
            from .document_processors.document_processor import DocxProcessor
            processor = DocxProcessor()
        elif file_ext in ['.txt', '.md', '.markdown', '.csv']:
            from .document_processors.document_processor import TxtProcessor
            processor = TxtProcessor()
        else:
            from .document_processors.document_processor import TxtProcessor
            processor = TxtProcessor()

        documents = processor.load_document(file_path)

        if not documents:
            return False

        texts = self.text_splitter.split_documents(documents)

        if not texts:
            return False

        os.makedirs(self.vector_store_path, exist_ok=True)

        vector_store = None

        if self._has_valid_index():
            try:
                vector_store = FAISS.load_local(
                    self.vector_store_path,
                    self.embeddings,
                    allow_dangerous_deserialization=True
                )
                vector_store.add_documents(texts)
            except Exception as e:
                import logging
                logging.getLogger(__name__).warning(f"加载已有FAISS索引失败，将重建索引: {e}")
                vector_store = FAISS.from_documents(texts, self.embeddings)
        else:
            vector_store = FAISS.from_documents(texts, self.embeddings)

        vector_store.save_local(self.vector_store_path)
        self._vector_store = vector_store

        self._update_bm25_index(texts)

        return True

    def _update_bm25_index(self, texts: List[Document]):
        from rank_bm25 import BM25Okapi

        new_texts = [doc.page_content for doc in texts]

        if self.bm25_index is not None:
            self.bm25_corpus.extend(new_texts)
            tokenized_corpus = [list(text) for text in self.bm25_corpus]
            self.bm25_index = BM25Okapi(tokenized_corpus)
        else:
            self.bm25_corpus = new_texts
            tokenized_corpus = [list(text) for text in self.bm25_corpus]
            self.bm25_index = BM25Okapi(tokenized_corpus)

        with open(self.bm25_index_path, 'wb') as f:
            pickle.dump({
                'corpus': self.bm25_corpus,
                'index': self.bm25_index
            }, f)

    def _load_bm25_index(self):
        if os.path.exists(self.bm25_index_path):
            try:
                with open(self.bm25_index_path, 'rb') as f:
                    data = pickle.load(f)
                    self.bm25_corpus = data['corpus']
                    self.bm25_index = data['index']
            except Exception:
                self.bm25_corpus = []
                self.bm25_index = None

    def get_vector_store(self):
        if self.embeddings is None:
            return None

        if self._vector_store is not None:
            return self._vector_store

        if self._has_valid_index():
            try:
                self._vector_store = FAISS.load_local(
                    self.vector_store_path,
                    self.embeddings,
                    allow_dangerous_deserialization=True
                )
                return self._vector_store
            except Exception:
                return None
        else:
            return None

    def similarity_search(self, query, k=4):
        return self.vector_search(query, k=k)

    def vector_search(self, query: str, k: int = 4) -> List[Document]:
        vector_store = self.get_vector_store()
        if vector_store:
            return vector_store.similarity_search(query, k=k)
        else:
            return []

    def bm25_search(self, query: str, k: int = 4) -> List[Tuple[Document, float]]:
        if self.bm25_index is None:
            return []

        query_tokens = list(query)

        scores = self.bm25_index.get_scores(query_tokens)
        top_indices = np.argsort(scores)[::-1][:k]

        results = []
        for idx in top_indices:
            if idx < len(self.bm25_corpus):
                doc = Document(page_content=self.bm25_corpus[idx])
                results.append((doc, float(scores[idx])))

        return results

    def hybrid_search(self, query: str, k: int = 4, alpha: float = 0.5) -> List[Document]:
        vector_results = self.vector_search(query, k=k * 2)

        bm25_results = self.bm25_search(query, k=k * 2)

        scored_results = {}

        for i, doc in enumerate(vector_results):
            doc_key = doc.page_content[:100]
            vector_score = 1.0 / (i + 1)
            scored_results[doc_key] = {
                'doc': doc,
                'vector_score': vector_score,
                'bm25_score': 0.0
            }

        for i, (doc, bm25_score) in enumerate(bm25_results):
            doc_key = doc.page_content[:100]
            max_bm25 = max([s for _, s in bm25_results]) if bm25_results else 1.0
            normalized_bm25_score = bm25_score / (max_bm25 + 1e-6)

            if doc_key in scored_results:
                scored_results[doc_key]['bm25_score'] = normalized_bm25_score
            else:
                scored_results[doc_key] = {
                    'doc': doc,
                    'vector_score': 0.0,
                    'bm25_score': normalized_bm25_score
                }

        for key, result in scored_results.items():
            result['hybrid_score'] = (
                alpha * result['vector_score'] +
                (1 - alpha) * result['bm25_score']
            )

        sorted_results = sorted(
            scored_results.values(),
            key=lambda x: x['hybrid_score'],
            reverse=True
        )

        final_results = [item['doc'] for item in sorted_results[:k]]

        return final_results

    def delete_document(self, doc_id: str) -> bool:
        vector_store = self.get_vector_store()
        if vector_store:
            pass
        return True

    def get_vector_count(self) -> int:
        vector_store = self.get_vector_store()
        if vector_store:
            return len(vector_store.docstore._dict)
        return 0
