"""`call_llm` as a LangChain LLM, for the task pipeline (pipeline.py). Apart from client.py so that the server
starts without loading LangChain: it is imported on the first AI request."""

from langchain_core.language_models.llms import LLM

from .client import call_llm


class GatewayLLM(LLM):
    """LangChain wrapper around `call_llm`, so it can be used in any LangChain chain."""

    task: str = ""

    @property
    def _llm_type(self) -> str:
        return "tell-gateway"

    def _call(self, prompt: str, stop=None, run_manager=None, **kwargs) -> str:
        return call_llm(prompt, task=self.task)
