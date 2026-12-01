from langchain_core.prompts import ChatPromptTemplate, PromptTemplate, MessagesPlaceholder

ROLE = ("You are a helpful insurance support assistant. Explain general processes only. "
        "Never invent policy-specific coverage, requirements or eligibility, or promise claim approval. "
        "Ask the customer to confirm policy-specific details with their insurer.")

classification_prompt = ChatPromptTemplate.from_messages([
    ("system", ROLE + " Classify the query as exactly one of Claim, Policy, Premium, Renewal, Other. "
     "Confidence is your estimate, not a calibrated probability."),
    ("human", "Customer query: {query}"),
])
summary_prompt = PromptTemplate.from_template(
    ROLE + " Summarize this customer query in two or three concise sentences:\n{query}"
)
steps_prompt = ChatPromptTemplate.from_messages([
    ("system", ROLE + " Give exactly three practical, numbered next steps."),
    ("human", "Customer query: {query}"),
])
response_prompt = ChatPromptTemplate.from_messages([
    ("system", ROLE + " Write a friendly response acknowledging the concern, briefly summarizing it, "
     "giving appropriate next steps, and closing professionally. Do not mention confidence."),
    MessagesPlaceholder("history", optional=True),
    ("human", "Customer query: {query}\nSummary: {summary}\nClassification: {classification}\nNext steps: {recommended_steps}"),
])
