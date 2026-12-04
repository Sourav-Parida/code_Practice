from dataclasses import dataclass, field
import os
from dotenv import load_dotenv

# Load settings and the API key from the project's .env file.
load_dotenv()

@dataclass
class Settings:
    chat_model: str = field(default_factory=lambda: os.getenv('CHAT_MODEL', 'gemini-3.5-flash-lite'))
    embedding_model: str = field(default_factory=lambda: os.getenv('EMBEDDING_MODEL', 'models/gemini-embedding-001'))
    vector_store: str = field(default_factory=lambda: os.getenv('VECTOR_STORE', 'chroma'))
    chroma_directory: str = field(default_factory=lambda: os.getenv('CHROMA_DIRECTORY', './.chroma'))
    chroma_collection: str = field(default_factory=lambda: os.getenv('CHROMA_COLLECTION', 'northstar_knowledge'))
    chunk_size: int = field(default_factory=lambda: int(os.getenv('CHUNK_SIZE', '900')))
    chunk_overlap: int = field(default_factory=lambda: int(os.getenv('CHUNK_OVERLAP', '150')))
    retrieval_k: int = field(default_factory=lambda: int(os.getenv('RETRIEVAL_K', '5')))
    history_window: int = field(default_factory=lambda: int(os.getenv('HISTORY_WINDOW', '6')))
    knowledge_base_dir: str = field(default_factory=lambda: os.getenv('KNOWLEDGE_BASE_DIR', 'data/knowledge_base'))

    def __post_init__(self):
        # Catch invalid settings before creating the index or starting chat.
        if self.vector_store.lower() != 'chroma':
            raise ValueError('Only the chroma vector store is supported.')
        if self.chunk_size <= 0 or not 0 <= self.chunk_overlap < self.chunk_size:
            raise ValueError('CHUNK_SIZE must be positive and CHUNK_OVERLAP must be smaller than it.')
        if self.retrieval_k < 1 or self.history_window < 1:
            raise ValueError('RETRIEVAL_K and HISTORY_WINDOW must be positive.')

settings = Settings()
