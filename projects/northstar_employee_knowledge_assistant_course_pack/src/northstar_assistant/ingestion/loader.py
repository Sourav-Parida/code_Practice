from pathlib import Path
from langchain_core.documents import Document


def load_knowledge_base(directory):
    # Read every Markdown policy, including files in subfolders.
    path = Path(directory)
    if not path.is_dir():
        raise ValueError(f'Knowledge base directory not found: {path}')
    documents = []
    for file in sorted(path.rglob('*.md')):
        text = file.read_text(encoding='utf-8-sig')
        metadata = {'source': file.as_posix(), 'title': file.stem}
        # The front matter contains details such as title, version and date.
        if text.startswith('---'):
            parts = text.split('---', 2)
            if len(parts) == 3:
                for line in parts[1].splitlines():
                    if ':' in line:
                        key, value = line.split(':', 1)
                        metadata[key.strip()] = value.strip().strip('"\'')
                text = parts[2].strip()
        documents.append(Document(page_content=text, metadata=metadata))
    if not documents:
        raise ValueError(f'No Markdown files found in {path}')
    return documents
