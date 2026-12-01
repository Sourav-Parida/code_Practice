import hashlib
import re
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter


def split_documents(documents, chunk_size, chunk_overlap):
    # Split each policy by heading first, then split long sections into chunks.
    splitter = RecursiveCharacterTextSplitter(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    chunks = []
    for document in documents:
        sections = re.split(r'(?m)^(?=#\s)', document.page_content)
        for section in sections:
            if not section.strip():
                continue
            match = re.match(r'#\s+(.+)', section)
            title = match.group(1).strip() if match else document.metadata.get('title', '')
            for position, content in enumerate(splitter.split_text(section)):
                metadata = dict(document.metadata)
                metadata['section'] = title
                # The same source and content produce the same ID on each run.
                identity = f"{metadata.get('source', '')}|{title}|{position}|{content}"
                metadata['chunk_id'] = hashlib.sha256(identity.encode('utf-8')).hexdigest()
                chunks.append(Document(page_content=content, metadata=metadata))
    return chunks
