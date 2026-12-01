from langchain_core.documents import Document
from ingestion.chunker import split_documents


def test_chunking_preserves_source_metadata():
    doc = Document(page_content='# Meals\nAllowance is 1200.', metadata={'source': 'policy.md', 'version': '1'})
    first = split_documents([doc], 100, 10)
    second = split_documents([doc], 100, 10)
    assert first[0].metadata['source'] == 'policy.md'
    assert first[0].metadata['version'] == '1'
    assert first[0].metadata['section'] == 'Meals'
    assert first[0].metadata['chunk_id'] == second[0].metadata['chunk_id']
