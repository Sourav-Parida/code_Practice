# University Library Helpdesk RAG

Weekly practice case study | 40–45 minutes | 30 marks | 8 functions | 10 checks

## 01  Scenario

A fictional university wants a library assistant that answers reader questions about borrowing, renewals, resources and facilities. Build a basic retrieval-augmented generation (RAG) pipeline using LangChain, Gemini embeddings and FAISS. Supply retrieved text to the chat model through a prompt.

## 02  Dataset and environment

library_knowledge_base.json contains 12 fictional library articles. Each JSON record has article_id (unique identifier), title (record name) and content (record text). Use the provided notebook and dataset in the assessment workspace. The required Python libraries are available in the configured environment.

## 03  How to complete the assessment

Open Show Instruction to read the requirements. Edit only the eight function bodies in solution.ipynb. Keep function names, parameters, return types and imports intact. Do not modify the dataset. Use the specified LangChain components; do not use TF-IDF or alternative vector stores. Save your work and select Run Test to check your implementation. No personal API key is required for automated grading.

## 04  Function requirements

### 01  load_library_articles()  (3 marks)

Read the UTF-8 JSON array in input order. Return one LangChain Document per record with unchanged content as page_content and metadata containing exactly article_id and title. An empty array returns an empty list.

### 02  split_library_articles()  (6 marks)

Use RecursiveCharacterTextSplitter with the supplied segment_size and segment_overlap, measured in characters with len. Keep other splitter options at their defaults. Split Document objects, not strings; preserve metadata and order. Assume non-negative overlap smaller than the chunk size.

### 03  initialize_embeddings()  (3 marks)

Return a GoogleGenerativeAIEmbeddings instance using model models/gemini-embedding-001 and the supplied key as google_api_key. Do not embed text here. Never hardcode or print the key.

## 04  Function requirements (continued)

### 04  create_library_index()  (3 marks)

Create and return an in-memory FAISS store using the supplied non-empty article chunks and embedding model. Use the default FAISS distance settings. Do not initialize a new embedding model or save the index to disk.

### 05  retrieve_library_articles()  (6 marks)

Return the top_k most similar Documents using the store’s similarity_search method and the supplied reader question. Preserve FAISS ranking. Assume the requested count is between one and the number of stored chunks.

### 06  format_library_context()  (3 marks)

Join page_content values in retrieval order using exactly two newline characters between documents. Do not add titles, metadata, leading or trailing separators. Return an empty string for an empty list.

### 07  build_prompt()  (3 marks)

Return a ChatPromptTemplate with exactly two input variables: context and question. Include the exact instruction “Answer using only the provided context.” and the fallback “I don't know.” Insert both variables, labelled Context: and Question:. Do not call a model.

### 08  generate_answer()  (3 marks)

Compose the supplied prompt, chat model and StrOutputParser using LangChain LCEL (pipe operator). Invoke the chain with the supplied question and context using the template variables question and context. Return its string output unchanged. Do not create a model inside this function.

## 05  Evaluation and submission

The 10 automated checks carry 3 marks each, for a total of 30 marks. Each check evaluates only one function using its own inputs. You can earn partial marks for any correctly implemented function even if all other functions are incomplete. Automated evaluation uses controlled model responses; live model response quality is not graded. Save your notebook, select Run Test, review the results and complete your submission using the assessment interface.
