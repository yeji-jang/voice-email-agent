"""
<LLM 모델>
- settings(.env) 설정값으로 멀티모달 챗 모델 인스턴스를 생성해 반환
- 모델이나 제공자(Gemini ↔ OpenAI 등)를 바꿀 때 코드 수정 없이 .env만 변경 가능

함수 구성 :
- get_llm()
    : init_chat_model로 BaseChatModel 생성 후 반환
      (model, model_provider, api_key, reasoning_effort 적용)
"""

from langchain.chat_models import init_chat_model
from langchain_core.language_models import BaseChatModel
from my_agent_practice.shared.core.config import settings

def get_llm() -> BaseChatModel :

    return init_chat_model(
        model=settings.LLM_MODEL,
        model_provider=settings.LLM_PROVIDER,
        api_key=settings.API_KEY,
        reasoning_effort=settings.REASONING_EFFORT,
    ) 