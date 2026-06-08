import os
 
import mlflow
 
_INITIALIZED = False
 
 
def _setup():
    global _INITIALIZED
    if _INITIALIZED:
        return
    uri = os.getenv("MLFLOW_TRACKING_URI")
    if uri:
        mlflow.set_tracking_uri(uri)
    mlflow.set_experiment(os.getenv("MLFLOW_EXPERIMENT", "self-rag-langgraph"))
    mlflow.langchain.autolog()
    _INITIALIZED = True
 
 
_setup()
