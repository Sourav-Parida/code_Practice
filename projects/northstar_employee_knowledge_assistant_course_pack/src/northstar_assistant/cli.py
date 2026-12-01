import argparse
import os
from config import settings


def main():
    # Choose whether to build the knowledge index or start a conversation.
    parser = argparse.ArgumentParser(description='Northstar employee knowledge assistant')
    parser.add_argument('command', choices=['ingest', 'chat'])
    args = parser.parse_args()
    if not os.getenv('GOOGLE_API_KEY'):
        parser.error('Set GOOGLE_API_KEY in .env before running this command.')
    if args.command == 'ingest':
        from ingestion.indexer import ingest
        print(f'Indexed {ingest()} chunks.')
        return

    from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
    from vectorstore.factory import create_vector_store
    from retrieval.retriever import create_retriever
    from chains.rag_chain import build_rag_chain
    from memory.history import ConversationHistoryStore
    from services.chat_service import ChatService

    # Open the existing index with the same embedding model used during ingestion.
    embeddings = GoogleGenerativeAIEmbeddings(model=settings.embedding_model)
    store = create_vector_store(embeddings, settings)
    
    if not store.get(include=[])['ids']:
        parser.error('The index is empty. Run the ingest command first.')
    model = ChatGoogleGenerativeAI(model=settings.chat_model)
    service = ChatService(build_rag_chain(create_retriever(store, settings), model), ConversationHistoryStore(settings.history_window))
    print('Ask a question. Type /clear to reset the conversation or /quit to exit.')
    # Keep one conversation in memory until the user clears it or exits.
    while True:
        try:
            question = input('\nYou: ').strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if question.lower() in ('/quit', '/exit'):
            break
        if question.lower() == '/clear':
            service.history_store.clear('cli')
            print('Conversation cleared.')
        elif question:
            try:
                print('\nAssistant:', service.ask('cli', question)['answer'])
            except Exception as error:
                print(f'Could not answer: {error}')


if __name__ == '__main__':
    main()
