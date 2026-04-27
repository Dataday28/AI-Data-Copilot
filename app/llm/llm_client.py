from langchain_openai import ChatOpenAI

class LLMClient:
    def __init__(self,api_key: str, base_url: str, model: str):
        self.api_key = api_key
        self.base_url = base_url
        self.model = model

    @property
    def llm(self):
        
        return ChatOpenAI(
            api_key=self.api_key,
            base_url=self.base_url,
            model=self.model
            )
        
    def invoke(self, prompt: str) -> str:
        return self.llm.invoke(prompt).content