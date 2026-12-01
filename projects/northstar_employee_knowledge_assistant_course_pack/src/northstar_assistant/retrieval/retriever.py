def create_retriever(vector_store, settings):
    # Find the k chunks whose embeddings are most similar to the question.
    return vector_store.as_retriever(search_type='similarity', search_kwargs={'k': settings.retrieval_k})
