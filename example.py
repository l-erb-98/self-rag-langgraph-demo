"""Demoskript: RAG-Graph ueber die Dokumente + SQL-Agent ueber die DB."""
import tracing  # noqa: F401 - MLflow Autolog
from graph import build_graph
from sql_agent import build_sql_agent

DB_PATH = "./db/covena.sqlite"


def run_rag(graph, question):
    print("=" * 78)
    print(f"FRAGE:    {question}")
    print("-" * 78)
    final = graph.invoke({
        "question": question,
        "documents": [],
        "generation": "",
        "attempts": 0,
    })
    print(f"ANTWORT:  {final['generation']}")
    print(f"(attempts={final['attempts']}, relevante_docs={len(final['documents'])})")


def run_sql(agent, customer_id, question):
    print("=" * 78)
    print(f"KUNDE {customer_id} | FRAGE: {question}")
    print("-" * 78)
    result = agent.invoke({"messages": [{"role": "user", "content": question}]})
    print(f"ANTWORT:  {result['messages'][-1].content}")


def main():
    graph = build_graph(docs_dir="./docs")
    
    run_rag(graph, "Wie lange ist die Widerrufsfrist nach einem Beitritt?")
    run_rag(graph, "Wie komme ich an einen Vertrag?")
    run_rag(graph, "Unterstuetzt Covena On-Premise-Deployment in einer air-gapped Umgebung?")

    print("\n\n### SQL-Agent ###\n")
    customer_1 = build_sql_agent(DB_PATH, customer_id=1)
    run_sql(customer_1, 1, "Welche Rahmenvertraege habe ich aktiv?")
    run_sql(customer_1, 1, "Bin ich dem Energie-Rahmenvertrag schon beigetreten?")
    run_sql(customer_1, 1, "Bin ich dem Logistik-Rahmenvertrag beigetreten?")

    # Tenant-Isolation: gleiche Frage, anderer Kunde, andere Antwort.
    customer_2 = build_sql_agent(DB_PATH, customer_id=2)
    run_sql(customer_2, 2, "Welche Rahmenvertraege habe ich aktiv?")


if __name__ == "__main__":
    main()
