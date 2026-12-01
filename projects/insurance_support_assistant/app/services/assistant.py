from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableLambda, RunnableParallel, RunnablePassthrough
from app.prompts.templates import classification_prompt, summary_prompt, steps_prompt, response_prompt
from app.schemas.classification import Classification


def validate_input(data):
    if not isinstance(data, dict) or not isinstance(data.get("query"), str) or not data["query"].strip():
        raise ValueError("Customer query cannot be empty.")
    return {**data, "query": data["query"].strip(), "history": data.get("history", [])}


def validate_analysis(data):
    if not isinstance(data["classification"], Classification):
        raise ValueError("Invalid classification returned by the model.")
    for key in ("summary", "recommended_steps"):
        if not isinstance(data[key], str) or not data[key].strip():
            raise ValueError(f"Invalid {key} returned by the model.")
    return data


def build_chains(model):
    parser = StrOutputParser()
    analysis = RunnableParallel(
        summary=summary_prompt | model | parser,
        classification=classification_prompt | model.with_structured_output(Classification),
        recommended_steps=steps_prompt | model | parser,
    ) | RunnableLambda(validate_analysis)
    # Keep the original query and history alongside the independent analysis.
    combined = RunnableParallel(input=RunnablePassthrough(), analysis=analysis) | RunnableLambda(
        lambda result: {**result["input"], **result["analysis"]}
    )
    response = response_prompt | model | parser
    return analysis, RunnableLambda(validate_input) | combined | response


class InsuranceAssistant:
    def __init__(self, model):
        self.analysis, self.pipeline = build_chains(model)

    def analyze(self, query):
        return self.analysis.invoke(validate_input({"query": query}))

    def invoke(self, query, history=None):
        return self.pipeline.invoke({"query": query, "history": history or []})

    def batch(self, queries):
        # Exceptions are returned per item so one failure does not hide other results.
        return self.pipeline.batch([{"query": q} for q in queries], return_exceptions=True)

    def stream(self, query, history=None):
        return self.pipeline.stream({"query": query, "history": history or []})
