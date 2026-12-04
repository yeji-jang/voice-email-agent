"""
<전역 로거 설정>
- 프로젝트 전체에서 같은 형식(시간, 레벨, 파일명:줄번호)으로 로그를 출력하도록 통일
- settings.LOGGING_MODE에 따라 로그 레벨 자동 전환 (debug → DEBUG / 그 외 → INFO)
- force=True로 uvicorn 기본 로거 설정을 덮어써 포맷 유지

구성 :
- (def) get_logger
    : 이름(기본값: settings.LOGGER_NAME)에 맞는 로거 객체 반환
- (var) logger
    : 다른 파일에서 바로 import해 쓰는 기본 전역 로거
"""

import logging

from my_agent_practice.shared.core.config import settings


log_mode = settings.LOGGING_MODE.lower()
log_level = logging.DEBUG if log_mode == "debug" else logging.INFO

# 로그 한 줄의 출력 모양
LOG_FORMAT = "%(asctime)s [%(levelname)s] %(name)s (%(filename)s:%(lineno)d) - %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

# 전역 로깅의 기본 설정 적용
logging.basicConfig(
    level=log_level,
    format=LOG_FORMAT,
    datefmt=DATE_FORMAT,
    force=True,             # uvicorn 기본 로거 설정 덮어쓰기
)

def get_logger(name : str | None = None) -> logging.Logger :
    logger_name = name or settings.LOGGER_NAME
    return logging.getLogger(logger_name)

logger = get_logger()
