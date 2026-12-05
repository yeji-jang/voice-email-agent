"""
<환경 설정 관리>
- .env 파일의 환경변수를 한 곳에서 읽어 전역 설정으로 제공
- 환경변수가 없어도 앱이 깨지지 않도록 기본값 관리

구성 :
- (class) Settings
    : LLM · PostgreSQL · 로깅 관련 설정값 모음
- (var) settings
    : 다른 파일에서 바로 import해 쓰는 전역 설정 인스턴스
"""

import os
from dotenv import load_dotenv

load_dotenv()

class Settings :
    # LLM 모델 설정
    API_KEY : str = os.getenv("GEMINI_API_KEY", "")
    LLM_PROVIDER : str = os.getenv("LLM_PROVIDER", "google_genai")
    LLM_MODEL : str = os.getenv("LLM_MODEL", "gemini-3.6-flash")
    REASONING_EFFORT : str = os.getenv("REASONING_EFFORT", "low")

    # PostgreSQL 접속 정보
    DATABASE_URL : str = os.getenv(
        "DATABASE_URL",
        "postgresql://postgres:postgres@localhost:5433/voicetoemail",
    )

    # 로깅 설정
    LOGGING_MODE : str = os.getenv("LOGGING_MODE", "debug")
    LOGGER_NAME : str = os.getenv("LOGGER_NAME", "voicetoemail-api")


settings = Settings()