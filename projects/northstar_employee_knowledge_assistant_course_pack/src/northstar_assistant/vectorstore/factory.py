from langchain_chroma import Chroma


def create_vector_store(embeddings, settings):
    # Chroma saves vectors on disk so they can be reused between runs.
    return Chroma(collection_name=settings.chroma_collection,
                persist_directory=settings.chroma_directory,
                embedding_function=embeddings)
