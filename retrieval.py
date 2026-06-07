from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from langchain_community.vectorstores import Chroma
from langchain.chat_models import init_chat_model
from langchain_openai import OpenAIEmbeddings
from glob import glob
from typing import Literal
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()


docs_list = []

for path in glob("./docs/*.txt"):
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()

    docs_list.append(
        Document(
            page_content=text,
            metadata={"source": path},
        )
    )
text_splitter = RecursiveCharacterTextSplitter.from_tiktoken_encoder(
    chunk_size=250, chunk_overlap=0
)
doc_splits = text_splitter.split_documents(docs_list)

vectorstore = Chroma.from_documents(
    documents=doc_splits,
    collection_name="rag-chroma",
    embedding=OpenAIEmbeddings(),
)
retriever = vectorstore.as_retriever()


### Retrieval Grader


# Data model
class GradeDocuments(BaseModel):
    """Binary score for relevance check on retrieved documents."""

    binary_score: Literal["yes", "no"]


# Prompt
system = """You are a grader assessing relevance of a retrieved document to a user question. \n
    It does not need to be a stringent test. The goal is to filter out erroneous retrievals. \n
    If the document contains keyword(s) or semantic meaning related to the user question, grade it as relevant. \n
    Give a binary score 'yes' or 'no' score to indicate whether the document is relevant to the question."""

grader = init_chat_model(
    model="openai:gpt-4o-mini", temperature=0
).with_structured_output(GradeDocuments)

question = "Covena?"
docs = retriever.invoke(question)
doc_txt = docs[1].page_content


response = grader.invoke(
    [
        {
            "role": "system",
            "content": system,
        },
        {
            "role": "user",
            "content": f"""Retrieved document:

{doc_txt}

User question:
{question}""",
        },
    ]
)
print(response)
print(doc_txt)
