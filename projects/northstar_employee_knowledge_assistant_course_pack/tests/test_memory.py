from memory.history import ConversationHistoryStore


def test_conversations_are_isolated():
    store = ConversationHistoryStore(window=1)
    store.append_turn('a', 'hello', 'hi')
    assert store.get_history('b') == []
    store.append_turn('a', 'next', 'answer')
    assert [m.content for m in store.get_history('a')] == ['next', 'answer']
    store.clear('a')
    assert store.get_history('a') == []
