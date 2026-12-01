from langchain_core.messages import HumanMessage, AIMessage


class ConversationHistoryStore:
    # Each conversation ID has its own in-memory list of messages.
    def __init__(self, window=6):
        self.window = window
        self.histories = {}

    def get_history(self, conversation_id):
        return list(self.histories.get(conversation_id, []))

    def append_turn(self, conversation_id, user_message, assistant_message):
        history = self.histories.setdefault(conversation_id, [])
        history.extend([HumanMessage(content=user_message), AIMessage(content=assistant_message)])
        # One turn contains two messages: the user's question and the answer.
        self.histories[conversation_id] = history[-2 * self.window:]

    def clear(self, conversation_id):
        self.histories.pop(conversation_id, None)
