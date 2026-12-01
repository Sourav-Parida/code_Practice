from langchain_core.documents import Document
from langchain_core.language_models.fake_chat_models import FakeListChatModel
from langchain_core.runnables import RunnableLambda
from chains.rag_chain import build_rag_chain, ABSTENTION
from services.chat_service import ChatService
from memory.history import ConversationHistoryStore


def test_empty_context_abstains():
    chain = build_rag_chain(RunnableLambda(lambda query: []), FakeListChatModel(responses=['unused']))
    assert chain.invoke({'question': 'Unknown?', 'history': []})['answer'] == ABSTENTION


def test_answer_and_follow_up_use_history():
    queries = []
    def retrieve(query):
        queries.append(query)
        return [Document(page_content='Meals: INR 1200.', metadata={'source': 'travel.md', 'section': 'Meals'})]
    model = FakeListChatModel(responses=['INR 1200 (travel.md, Meals)', 'contractor meal allowance', 'Contract terms apply (travel.md, Meals)'])
    service = ChatService(build_rag_chain(RunnableLambda(retrieve), model), ConversationHistoryStore())
    result = service.ask('a', 'What is the meal allowance?')
    assert 'travel.md' in result['answer']
    assert result['sources'][0]['section'] == 'Meals'
    service.ask('a', 'What about contractors?')
    assert queries == ['What is the meal allowance?', 'contractor meal allowance']
    assert len(service.history_store.get_history('a')) == 4
