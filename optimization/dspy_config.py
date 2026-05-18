# pyrefly: ignore [missing-import]
import dspy
from config.settings import settings


def configure_dspy():
    lm = dspy.LM(
        model=f"openai/{settings.llm_model}",
        api_base=settings.llm_base_url,
        api_key=settings.llm_api_key,
        model_type="chat",
        temperature=0
    )

    dspy.configure(lm=lm)
    return lm