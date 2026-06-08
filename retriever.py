"""Chroma retriever fuer die Covena docs."""

from glob import glob

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter


def build_retriever(docs_dir="./docs", chunk_size=250, chunk_overlap=0, k=3):
    docs = []
    for path in sorted(glob(f"{docs_dir}/*.txt")):
        with open(path, encoding="utf-8") as f:
            docs.append(Document(page_content=f.read(), metadata={"source": path}))

    splitter = RecursiveCharacterTextSplitter.from_tiktoken_encoder(
        chunk_size=chunk_size, chunk_overlap=chunk_overlap
    )
    chunks = splitter.split_documents(docs)

    vectorstore = Chroma.from_documents(
        documents=chunks,
        collection_name="rag-chroma",
        embedding=OpenAIEmbeddings(),
    )
    return vectorstore.as_retriever(search_kwargs={"k": k})
