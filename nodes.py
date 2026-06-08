"""Pydantic models, prompts and the node functions for the self-correcting RAG graph."""

from typing import Literal

from langchain_core.language_models import BaseChatModel
from langchain_core.vectorstores import VectorStoreRetriever
from pydantic import BaseModel

LANGUAGE = "German"


#Pydantic Models

class GradeDocuments(BaseModel):
    """Binary relevance score for a retrieved document."""
    binary_score: Literal["yes", "no"]


class RewrittenQuestion(BaseModel):
    """Reformulated question for better retrieval."""

    rewritten_question: str


# PROMPTS
GRADER_PROMPT = """You are a grader assessing relevance of a retrieved document to a user question.
It does not need to be strict - the goal is to filter out clearly irrelevant retrievals.
If the document contains keywords or semantic meaning related to the question, grade it relevant.
Give a binary 'yes' or 'no' score."""

REWRITE_PROMPT = f"""A user question led to poor retrieval results.
Understand the user's intent first, then rewrite the question more precisely for semantic search.
Return only the rewritten question, in {LANGUAGE}."""

GENERATOR_PROMPT = f"""Answer the user question based on the given context documents only.
Be precise and do not hallucinate. If the context does not answer the question, say so honestly.
Answer in {LANGUAGE}."""

NO_ANSWER_MESSAGE = (
    "Zu dieser Frage finde ich in der Wissensbasis keine passenden Informationen."
)


# Nodes

class GraphNodes:
    """Bundles retriever + LLM and exposes the graph's node functions."""

    def __init__(self, retriever: VectorStoreRetriever, llm: BaseChatModel):
        self.retriever = retriever
        self.llm = llm
        self.grader = llm.with_structured_output(GradeDocuments)
        self.rewriter = llm.with_structured_output(RewrittenQuestion)

    def retrieve(self, state):
        docs = self.retriever.invoke(state["question"])
        return {"documents": [d.page_content for d in docs]}

    def grade(self, state):
        # per-doc grading; nur die als 'yes' gewerteten Chunks bleiben drin
        relevant = []
        for doc in state["documents"]:
            result = self.grader.invoke([
                {"role": "system", "content": GRADER_PROMPT},
                {"role": "user", "content": f"Document:\n{doc}\n\nQuestion: {state['question']}"},
            ])
            if result.binary_score == "yes":
                relevant.append(doc)
        return {"documents": relevant}

    def generate(self, state):
        context = "\n\n---\n\n".join(state["documents"])
        response = self.llm.invoke([
            {"role": "system", "content": GENERATOR_PROMPT},
            {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {state['question']}"},
        ])
        return {"generation": response.content}

    def rewrite(self, state):
        result = self.rewriter.invoke([
            {"role": "system", "content": REWRITE_PROMPT},
            {"role": "user", "content": f"Question: {state['question']}"},
        ])
        return {
            "question": result.rewritten_question,
            "attempts": state.get("attempts", 0) + 1,
        }

    def no_answer(self, state):
        return {"generation": NO_ANSWER_MESSAGE}
