"""Ten independent pytest items (3 marks each). No live API calls.
Run from project_files: python -m pytest test.py -v
Examiner: RAG_NOTEBOOK=solution_with_code.ipynb python -m pytest test.py -v
"""
import ast
import json
import os
from pathlib import Path
from unittest.mock import patch

import nbformat
import pytest
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings
from langchain_core.language_models.fake_chat_models import FakeListChatModel
from langchain_core.prompts import ChatPromptTemplate
from langchain_community.vectorstores import FAISS
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pydantic import Field

ROOT = Path(__file__).resolve().parent


@pytest.fixture
def student(monkeypatch):
    """Load imports and function definitions only; ignore interactive demo cells."""
    monkeypatch.setenv("LANGCHAIN_TRACING_V2", "false")
    monkeypatch.setenv("LANGSMITH_TRACING", "false")
    name = os.environ.get("RAG_NOTEBOOK", "solution.ipynb")
    path = Path(name)
    if not path.is_absolute() and not path.is_file():
        path = ROOT / path
    notebook = nbformat.read(path, as_version=4)
    namespace = {"__name__": "rag_submission"}
    for cell in notebook.cells:
        if cell.cell_type != "code":
            continue
        tree = ast.parse(cell.source)
        nodes = [node for node in tree.body if isinstance(node, (
            ast.Import, ast.ImportFrom, ast.FunctionDef, ast.ClassDef
        ))]
        module = ast.Module(body=nodes, type_ignores=[])
        exec(compile(module, name, "exec"), namespace)
    return namespace


class FixedEmbeddings(Embeddings):
    """Small synthetic vectors, not Gemini outputs. Distances have no ties."""
    def __init__(self, vectors):
        self.vectors = vectors
        self.document_calls = []
        self.query_calls = []

    def embed_documents(self, texts):
        self.document_calls.append(list(texts))
        return [list(self.vectors[text]) for text in texts]

    def embed_query(self, text):
        self.query_calls.append(text)
        return list(self.vectors[text])


class RecordingChatModel(FakeListChatModel):
    """A real LangChain fake chat model that captures the delivered messages."""
    seen_messages: list = Field(default_factory=list)

    def _call(self, messages, stop=None, run_manager=None, **kwargs):
        self.seen_messages.extend(messages)
        return super()._call(messages, stop=stop, run_manager=run_manager, **kwargs)


@pytest.fixture
def retrieval_data():
    docs = [
        Document(page_content="Printing is available near the computer area.", metadata={"article_id": "P", "title": "Printing"}),
        Document(page_content="Students may borrow six standard books.", metadata={"article_id": "B", "title": "Borrowing"}),
        Document(page_content="Standard loans can be renewed twice.", metadata={"article_id": "R", "title": "Renewals"}),
    ]
    question = "How many books can I borrow at once?"
    embeddings = FixedEmbeddings({
        docs[0].page_content: [0.0, 1.0],
        docs[1].page_content: [1.0, 0.0],
        docs[2].page_content: [0.8, 0.25],
        question: [0.96, 0.04],
    })
    return docs, question, embeddings


def test_01_load_documents(student, tmp_path):
    records = [
        {"article_id": "A2", "title": "Study rooms", "content": "Rooms can be booked for two hours."},
        {"article_id": "A1", "title": "Café", "content": "Printing costs INR 2 per page."},
    ]
    path = tmp_path / "articles.json"
    path.write_text(json.dumps(records, ensure_ascii=False), encoding="utf-8")
    result = student["load_library_articles"](str(path))
    assert isinstance(result, list) and len(result) == 2
    for doc, row in zip(result, records):
        assert isinstance(doc, Document)
        assert doc.page_content == row["content"]
        assert doc.metadata == {"article_id": row["article_id"], "title": row["title"]}
    path.write_text("[]", encoding="utf-8")
    assert student["load_library_articles"](str(path)) == []


def test_02_split_size(student):
    docs = [Document(page_content="alpha beta gamma delta epsilon zeta eta theta")]
    actual = student["split_library_articles"](docs, 17, 0)
    expected = RecursiveCharacterTextSplitter(chunk_size=17, chunk_overlap=0, length_function=len).split_documents(docs)
    assert len(actual) > 1
    assert [d.page_content for d in actual] == [d.page_content for d in expected]
    assert all(isinstance(d, Document) and len(d.page_content) <= 17 for d in actual)


def test_03_split_overlap_and_metadata(student):
    docs = [Document(page_content="abcdefghijklmnopqrstuvwxyz", metadata={"article_id": "X"}),
            Document(page_content="0123456789abcdef", metadata={"article_id": "Y"})]
    actual = student["split_library_articles"](docs, 10, 3)
    expected = RecursiveCharacterTextSplitter(chunk_size=10, chunk_overlap=3, length_function=len).split_documents(docs)
    assert [(d.page_content, d.metadata) for d in actual] == [(d.page_content, d.metadata) for d in expected]
    assert actual[0].page_content[-3:] == actual[1].page_content[:3]
    assert actual[-1].metadata == {"article_id": "Y"}


def test_04_initialize_gemini_embeddings(student):
    with patch.dict(student) as ns:
        from unittest.mock import Mock
        constructor = Mock(name="GoogleGenerativeAIEmbeddings")
        ns["GoogleGenerativeAIEmbeddings"] = constructor
        result = ns["initialize_embeddings"]("unit-test-key")
        constructor.assert_called_once_with(model="models/gemini-embedding-001", google_api_key="unit-test-key")
        assert result is constructor.return_value


def test_05_create_vector_store(student, retrieval_data):
    docs, _, embeddings = retrieval_data
    store = student["create_library_index"](docs, embeddings)
    assert isinstance(store, FAISS)
    assert store.index.ntotal == len(docs)
    assert embeddings.document_calls == [[d.page_content for d in docs]]
    stored = [store.docstore.search(store.index_to_docstore_id[n]) for n in range(len(docs))]
    assert [(d.page_content, d.metadata) for d in stored] == [(d.page_content, d.metadata) for d in docs]


def test_06_retrieve_top_k(student, retrieval_data):
    docs, question, embeddings = retrieval_data
    store = FAISS.from_documents(docs, embeddings)
    result = student["retrieve_library_articles"](store, question, 2)
    assert [d.metadata["article_id"] for d in result] == ["B", "R"]
    assert [d.metadata["article_id"] for d in student["retrieve_library_articles"](store, question, 1)] == ["B"]
    assert embeddings.query_calls == [question, question]


def test_07_format_context(student):
    docs = [Document(page_content="Second", metadata={"title": "Ignored"}), Document(page_content="First")]
    assert student["format_library_context"](docs) == "Second\n\nFirst"
    assert student["format_library_context"]([]) == ""


def test_08_build_prompt(student):
    prompt = student["build_prompt"]()
    assert isinstance(prompt, ChatPromptTemplate)
    assert set(prompt.input_variables) == {"context", "question"}
    rendered = "\n".join(m.content for m in prompt.format_messages(context="CTX-123", question="Q-456"))
    assert "Answer using only the provided context." in rendered
    assert "I don't know." in rendered
    assert "Context:" in rendered and "CTX-123" in rendered
    assert "Question:" in rendered and "Q-456" in rendered


def test_09_generate_answer(student):
    prompt = ChatPromptTemplate.from_template("Special prompt: {question}\nEvidence: {context}")
    model = RecordingChatModel(responses=["  Controlled response.  "])
    result = student["generate_answer"]("test query", "test evidence", prompt, model)
    assert isinstance(result, str) and result == "  Controlled response.  "
    assert len(model.seen_messages) == 1
    assert model.seen_messages[0].content == "Special prompt: test query\nEvidence: test evidence"


def test_10_retrieve_alternative_query(student, retrieval_data):
    docs, _, embeddings = retrieval_data
    question = 'Where can I print?'
    embeddings.vectors[question] = [0.04, 0.96]
    store = FAISS.from_documents(docs, embeddings)
    result = student['retrieve_library_articles'](store, question, 3)
    assert isinstance(result, list)
    assert all(isinstance(doc, Document) for doc in result)
    assert [doc.metadata['article_id'] for doc in result] == ['P', 'R', 'B']
    assert embeddings.query_calls == [question]
