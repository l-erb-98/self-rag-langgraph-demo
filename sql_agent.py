"""Minimal SQL agent for the Covena contract DB.

Security model
--------------
The LLM is not allowed to write SQL or to specify which tenant to query. It can
only pick from a fixed set of tools whose signatures do not expose the tenant.

1. No raw SQL: the model picks from a small whitelist of typed tools.
2. Tenant key out of band: customer_id is set in ContractsDB at construction
   time (in production: from the auth layer), never in a tool parameter.
3. Parameterized queries only - no f-string SQL.
4. Read-only sqlite connection as a second line of defense.
"""

import tracing  # noqa: F401 - MLflow Autolog

import sqlite3
from dataclasses import dataclass

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.tools import tool
from langgraph.prebuilt import create_react_agent

load_dotenv()

MODEL = "openai:gpt-4o-mini"
DEFAULT_DB_PATH = "./db/covena.sqlite"
DEFAULT_CUSTOMER_ID = 1  # nur fuer dev/Studio; produktiv aus dem Auth-Layer

SYSTEM_PROMPT = (
    "You are an assistant for a contract portal. Answer questions about the "
    "currently authenticated customer's contract memberships using the provided "
    "tools. You cannot query other customers' data and must not attempt to. "
    "Answer in German."
)


@dataclass
class ContractsDB:
    """Data-access layer. Tenant filter is enforced HERE, not in the prompt."""

    db_path: str
    customer_id: int  # in production: aus dem Auth-Kontext, nicht vom Modell

    def _connect(self):
        # read-only, falls trotzdem mal jemand ein UPDATE in einem Tool versucht
        return sqlite3.connect(f"file:{self.db_path}?mode=ro", uri=True)

    def list_memberships(self, status=None):
        sql = """
            SELECT k.name, k.type, m.status, m.joined_date
            FROM memberships m
            JOIN contracts k ON k.contract_id = m.contract_id
            WHERE m.customer_id = ?
        """
        params = [self.customer_id]
        if status:
            sql += " AND m.status = ?"
            params.append(status)
        with self._connect() as con:
            rows = con.execute(sql, params).fetchall()
        return [
            {"contract": r[0], "type": r[1], "status": r[2], "joined_date": r[3]}
            for r in rows
        ]

    def find_membership(self, name_fragment):
        with self._connect() as con:
            row = con.execute(
                """
                SELECT k.name, m.status, m.joined_date
                FROM memberships m
                JOIN contracts k ON k.contract_id = m.contract_id
                WHERE m.customer_id = ?
                  AND lower(k.name) LIKE lower(?)
                """,
                (self.customer_id, f"%{name_fragment}%"),
            ).fetchone()
        if row is None:
            return None
        return {"contract": row[0], "status": row[1], "joined_date": row[2]}


def build_sql_agent(db_path=DEFAULT_DB_PATH, customer_id=DEFAULT_CUSTOMER_ID):
    db = ContractsDB(db_path=db_path, customer_id=customer_id)

    @tool
    def list_my_contracts(status: str | None = None):
        """List the current customer's contract memberships.

        Optional status filter: 'aktiv', 'ausstehend', 'widerrufen' or 'gekuendigt'.
        """
        return db.list_memberships(status=status)

    @tool
    def find_my_contract(name_fragment: str):
        """Find one of the current customer's memberships by a fragment of the contract name."""
        return db.find_membership(name_fragment)

    llm = init_chat_model(model=MODEL, temperature=0)
    return create_react_agent(
        llm,
        tools=[list_my_contracts, find_my_contract],
        prompt=SYSTEM_PROMPT,
    )
