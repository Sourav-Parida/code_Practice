# Northstar Employee Knowledge Assistant — Course Project

## Problem statement
Build a conversational knowledge assistant for Northstar employees. It must answer questions from the supplied synthetic policy corpus, retrieve and cite supporting sources, use conversation-scoped short-term memory for follow-ups, and abstain when the corpus does not support an answer. This is educational synthetic data, not a real company's policy.

## Learning objectives
Bring together LangChain document loading, splitting, embeddings, vector stores, retrievers, prompts, LCEL/chains, output parsing and conversation history. Keep the design modular so evaluation, guardrails and observability can be added after those topics are taught.

## Functional requirements
1. Load all Markdown files under `data/knowledge_base/`; PDF support is optional.
2. Split documents with configurable chunk size/overlap. Preserve source, title, section, version/effective date and a stable chunk ID.
3. Choose either persistent Chroma or PostgreSQL + pgvector. Keep backend setup behind `vectorstore/factory.py`.
4. Start with similarity retrieval and configurable `k`. Return source metadata with each result.
5. Build a LangChain RAG chain. The prompt must answer only from supplied context, treat retrieved content as data (not instructions), and abstain if evidence is insufficient.
6. Add short-term conversation memory keyed by `conversation_id`. Follow-ups should use the same session history; different sessions must never share history.
7. Provide a CLI. FastAPI is optional.
8. Make ingestion repeatable and avoid accidental duplicate inserts. Never silently wipe a persistent index.

## Deliverables
- Working implementation under `src/`.
- Choose `requirements.txt` OR `environment.yml` for setup.
- `.env.example` with placeholders only.
- Setup, ingestion and run instructions.
- At least five automated tests.
- Demonstrate direct, multi-part, follow-up and unsupported questions with source citations.
- Explain why Chroma or pgvector was selected.

## Suggested acceptance questions
- What is the standard domestic meal allowance?
- Do I need approval before booking an international flight?
- How many days in advance should three consecutive days of annual leave be requested?
- Can a contractor use the home-office equipment reimbursement?
- What should I do if I suspect a phishing email?
- What is the standard laptop refresh cycle?
- Does the travel policy pay for personal weekend extensions?
- What if an expense claim is submitted late?
- Can company files be stored in a personal cloud drive?
- Which policy owner should answer a question about information retention?

Try follow-ups: “What about contractors?”, “Does that require manager approval?”, “Which document says that?”

## Out of scope until taught
Do not implement these prematurely. Keep clean extension points.

| Later phase | Topics to add |
|---|---|
| Evaluation | Precision@K, Recall@K, MRR, MAP, NDCG; RAGAS context precision/recall, faithfulness, answer relevancy/correctness; BERTScore; golden datasets and regression |
| Guardrails | Input validation, prompt-injection resilience, source-grounded output validation, abstention, privacy and safe logging |
| Observability | Tracing, latency, token usage, error rates, cost, LangSmith or approved alternative |

## Important design constraints
- Keep ingestion separate from query-time execution; do not embed on every question.
- Memory is not the same as the knowledge base. Keep chat history session-scoped.
- Do not log secrets or unnecessary employee conversation data.
- The assistant cannot approve leave, expenses, access or policy exceptions. Those decisions belong to authorized people.

## Setup and run

Run these commands from the project root in PowerShell (Python 3.11 or newer):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Put your Google API key in `GOOGLE_API_KEY` in `.env`. Make sure your Google account has access to the configured chat and embedding models. The API may incur charges. You can change models and retrieval settings in `.env`.

```powershell
python src/northstar_assistant/cli.py ingest
python src/northstar_assistant/cli.py chat
python -m pytest -q
```

The script uses simple imports such as `from ingestion.loader import ...`. Run it from the project root so the default data and index paths resolve correctly. In chat, use `/clear` to start a fresh conversation and `/quit` to exit. Conversation history is held in memory and is lost when the program exits.

Ingestion upserts deterministic chunk IDs, then removes stale chunks from the configured collection after the new chunks have been written. Therefore, use a dedicated collection for this knowledge base. Re-run ingestion after changing documents, chunk settings, or embedding model. If changing embedding models produces incompatible vector dimensions, choose a new collection name (or explicitly remove the old index yourself); the program does not wipe the index. Back up the index before changing its contents if needed.

Chroma was chosen because it persists locally and needs no database server, making it simple for a course project. The RAG chain rewrites follow-up questions for retrieval, supplies retrieved text as context, and asks the model for citations and abstention. Retrieval always returns nearest matches, so the model must decide whether they support an answer; citation correctness and abstention are not independently verified. Treat answers as guidance and consult the cited policies and their owners for decisions.

## Example questions to try

These are illustrative expected answers from the synthetic documents, not recorded model output:

- **Direct:** What is the domestic meal allowance? INR 1,200 per full travel day and up to INR 600 for a partial day, for approved overnight business travel (Travel and Expense Policy, Meals and incidentals).
- **Multi-part:** Who approves international travel and who pays for a personal extension? The line manager and budget owner approve before purchase; the employee pays incremental personal costs (Travel and Expense Policy, Approval and Personal extensions).
- **Follow-up:** What about contractors? Contractors follow their signed contract terms; employee allowances do not automatically apply (Travel and Expense Policy, Contractors).
- **Unsupported:** What is Northstar's stock price? The supplied policy documents do not provide that information.
