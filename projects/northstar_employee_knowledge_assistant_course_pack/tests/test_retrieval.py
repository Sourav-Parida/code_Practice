from types import SimpleNamespace
from langchain_core.documents import Document
from langchain_core.runnables import RunnableLambda
from retrieval.retriever import create_retriever


def test_retrieved_documents_include_source():
    class FakeStore:
        def as_retriever(self, search_type, search_kwargs):
            assert search_type == 'similarity' and search_kwargs['k'] == 3
            return RunnableLambda(lambda query: [Document(page_content='Policy', metadata={'source': 'policy.md'})])
    docs = create_retriever(FakeStore(), SimpleNamespace(retrieval_k=3)).invoke('question')
    assert docs[0].metadata['source'] == 'policy.md'
