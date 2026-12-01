from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables import RunnableLambda
from chains.prompts import prompt

ABSTENTION = 'I do not know based on the supplied policies.'


def build_rag_chain(retriever, chat_model):
    # Turn follow-ups like "What about contractors?" into searchable questions.
    rewrite_prompt = ChatPromptTemplate.from_messages([
        ('system', 'Rewrite the latest question as a standalone search query using the conversation history. Return only the search query; do not answer.'),
        MessagesPlaceholder('history'),
        ('human', '{question}'),
    ])
    rewrite = rewrite_prompt | chat_model | StrOutputParser()
    answer = prompt | chat_model | StrOutputParser()

    def run(inputs):
        question = inputs['question']
        history = inputs.get('history', [])
        query = rewrite.invoke({'question': question, 'history': history}) if history else question
        
        # Retrieve relevant policy chunks; do not ask the model if none exist.
        documents = retriever.invoke(query)
        if not documents:
            return {'answer': ABSTENTION, 'sources': []}
        
        # Include source and section names so the model can cite its evidence.
        context = '\n\n'.join(
            f"Source: {doc.metadata.get('source', 'unknown')} | Section: {doc.metadata.get('section', 'unknown')}\n{doc.page_content}"
            for doc in documents
        )
        response = answer.invoke({'context': context, 'history': history, 'question': question})
        return {'answer': response, 'sources': [doc.metadata for doc in documents]}

    # Wrap the function so callers can use LangChain's invoke() interface.
    return RunnableLambda(run)
