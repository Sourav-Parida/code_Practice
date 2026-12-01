from config import settings
from ingestion.loader import load_knowledge_base
from ingestion.chunker import split_documents
from vectorstore.factory import create_vector_store
from langchain_google_genai import GoogleGenerativeAIEmbeddings


def ingest():
    # Load policies, split them, and embed the chunks into the persistent store.
    documents = load_knowledge_base(settings.knowledge_base_dir)
    chunks = split_documents(documents, settings.chunk_size, settings.chunk_overlap)
    embeddings = GoogleGenerativeAIEmbeddings(model=settings.embedding_model)
    store = create_vector_store(embeddings, settings)
    # Add first; only remove stale records after the new index was written successfully.
    old_ids = set(store.get(include=[])['ids'])
    ids = [chunk.metadata['chunk_id'] for chunk in chunks]
    store.add_documents(chunks, ids=ids)
    # Remove chunks that belonged to an earlier version of the knowledge base.
    stale_ids = list(old_ids - set(ids))
    if stale_ids:
        store.delete(ids=stale_ids)
    return len(chunks)
