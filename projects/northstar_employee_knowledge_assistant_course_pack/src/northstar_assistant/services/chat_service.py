class ChatService:
    def __init__(self, rag_chain, history_store):
        self.rag_chain = rag_chain
        self.history_store = history_store

    def ask(self, conversation_id, question):
        # Pass only this conversation's history to the chain, then save the turn.
        result = self.rag_chain.invoke({'question': question, 'history': self.history_store.get_history(conversation_id)})
        self.history_store.append_turn(conversation_id, question, result['answer'])
        return result
