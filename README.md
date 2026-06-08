# self-rag-langgraph

A small demo project for building, running, and observing self-correcting RAG workflows with LangGraph and MLflow.

The repository contains two example agents:

1. **A self-correcting RAG agent**
   A LangGraph-based workflow that retrieves relevant documents, checks whether the retrieved context is useful, and rewrites the question when the first retrieval attempt is not good enough.

2. **A tenant-isolated SQL agent**
   A minimal SQL agent that answers questions over a SQLite contracts database while keeping tenant access isolated.

The project also includes **MLflow-based agent tracing**, so every run can be inspected step by step — including retrieval, grading decisions, tool calls, latency, and intermediate inputs/outputs.

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env
```

Then add your OpenAI API key to `.env`:

```bash
OPENAI_API_KEY=...
```

## Run the demo

```bash
python example.py
```

The demo runs both agent paths:

* the self-correcting LangGraph RAG workflow
* the tenant-aware SQL agent

## Agent tracing with MLflow

This project uses MLflow to make the agent behavior easier to inspect and debug.

Start a local MLflow server:

```bash
mlflow server --port 5000
```

In another terminal, point the project to the tracking server:

```bash
export MLFLOW_TRACKING_URI=http://localhost:5000
python example.py
```

Then open:

```text
http://localhost:5000
```

Runs are logged under the `self-rag-langgraph` experiment.

Each run includes traces for individual agent steps, such as:

* retrieved documents
* grading decisions
* rewritten questions
* tool calls
* inputs and outputs of intermediate steps
* latency per step

This makes it easier to understand why the agent produced a certain answer, where it used external tools, and where the workflow could be improved.

## Project layout

| File           | Description                                                                            |
| -------------- | -------------------------------------------------------------------------------------- |
| `retriever.py` | Chroma retriever with OpenAI embeddings over the documents in `docs/`                  |
| `nodes.py`     | Pydantic models, prompts, and node functions for the RAG workflow                      |
| `graph.py`     | LangGraph state, routing logic, and orchestration for the self-correcting RAG workflow |
| `sql_agent.py` | Minimal SQL agent with whitelisted tools, parameterized queries, and tenant isolation  |
| `tracing.py`   | MLflow tracing setup; safe to call multiple times                                      |
| `example.py`   | Demo script for the LangGraph RAG workflow, SQL agent, and tenant-isolation checks     |

## References

This project is inspired by the Self-RAG example from the LangGraph repository and builds on the LangGraph and LangChain documentation.

* [LangGraph Self-RAG example](https://github.com/langchain-ai/langgraph/blob/main/examples/rag/langgraph_self_rag.ipynb)
* [LangGraph documentation](https://langchain-ai.github.io/langgraph/)
* [LangChain documentation](https://docs.langchain.com/)
