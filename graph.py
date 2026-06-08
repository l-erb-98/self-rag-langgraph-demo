"""Self-correcting RAG graph: retrieve -> grade -> (generate | rewrite -> retrieve)."""

import tracing  # noqa: F401 - MLflow Autolog
from typing import Literal, TypedDict

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langgraph.graph import END, START, StateGraph

from nodes import GraphNodes
from retriever import build_retriever

load_dotenv()

MODEL = "openai:gpt-4o-mini"
MAX_REWRITES = 2


class GraphState(TypedDict):
    question: str
    documents: list[str]
    generation: str
    attempts: int


def decide_after_grade(state: GraphState) -> Literal["generate", "rewrite", "no_answer"]:
    if state["documents"]:
        return "generate"
    if state.get("attempts", 0) >= MAX_REWRITES:
        return "no_answer"
    return "rewrite"


def build_graph(docs_dir="./docs"):
    retriever = build_retriever(docs_dir=docs_dir)
    llm = init_chat_model(model=MODEL, temperature=0)
    n = GraphNodes(retriever, llm)

    g = StateGraph(GraphState)
    g.add_node("retrieve", n.retrieve)
    g.add_node("grade", n.grade)
    g.add_node("generate", n.generate)
    g.add_node("rewrite", n.rewrite)
    g.add_node("no_answer", n.no_answer)

    g.add_edge(START, "retrieve")
    g.add_edge("retrieve", "grade")
    g.add_conditional_edges(
        "grade",
        decide_after_grade,
        {"generate": "generate", "rewrite": "rewrite", "no_answer": "no_answer"},
    )
    g.add_edge("rewrite", "retrieve")
    g.add_edge("generate", END)
    g.add_edge("no_answer", END)

    return g.compile()
