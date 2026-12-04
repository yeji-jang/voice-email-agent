"""
<FastAPI 전역 예외 처리기>

- 앱 전역에서 발생하는 예외를 가로채 표준 APIResponse.fail() JSON으로 변환
- 커스텀 예외(SharedException), 요청 검증 오류(422), 예상치 못한 예외(500)를 일괄 처리

함수 구성 :
- register_exception_handlers(app)
    : FastAPI 앱에 전역 예외 처리기를 등록 (main.py에서 호출)
    1) shared_exception_handler
        - SharedException 처리
        - 지정된 status_code, error_code 응답 + warning 로그
    2) validation_exception_handler
        - 요청 데이터 검증 오류 처리
        - 422 응답 + warning 로그
    3) unhandled_exception_handler
        - 예상치 못한 일반 Exception 처리 
        - 500 응답 + exception 로그
"""

from typing import Any
from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from my_agent_practice.shared.core.exceptions import SharedException
from my_agent_practice.shared.core.logger import logger
from my_agent_practice.shared.core.schemas import APIResponse


# (공통) 중복되는 형식
def _error_response(
    request : Request,
    status_code : int,
    message : str,
    code : str,
    errors : Any | None=None,
    is_unexpected : bool = False,   # 예상치 못한 버그인지
) -> JSONResponse : 
    """
    에러 로그 기록 + 실패 응답 JSON 생성을 한 곳에서 처리
    """

    detail = errors or message
    log_msg = f"[{code}] {request.method} {request.url.path} - {detail}"

    if is_unexpected :
        # 예상 못한 버그는 스택 트레이스까지 기록
        logger.exception(log_msg) 
    else : 
        # 일반 에러는 경고 한 줄만 기록
        logger.warning(log_msg)  

    body = APIResponse.fail(
        message=message,
        code=code,
        errors=errors
    )

    # Pydantic 객체를 파이썬 dict로 변환하고 json으로 안전하게 변환함
    return JSONResponse(
        status_code=status_code,
        content=body.model_dump(mode="json")
    )


def register_exception_handlers(app : FastAPI) -> None :

    # 1)  커스텀 예외 (SharedException 및 하위 예외)
    @app.exception_handler(SharedException)
    async def shared_exception_handler(
        request : Request,
        exc : SharedException,
    ) -> JSONResponse :
        
        return _error_response(
            request,
            exc.status_code,
            exc.message,
            exc.error_code,
            exc.errors
        )

    # 2) 요청 데이터 검증 오류 (422)
    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        request : Request,
        exc : RequestValidationError,
    ) -> JSONResponse :

        errors_map : dict[str, list[str]] = {}

        for err in exc.errors() :
            loc = ".".join(str(item) for item in err["loc"] if item != "body")
            errors_map.setdefault(loc or "non_field_errors", []).append(err["msg"])

        return _error_response(
            request,
            status.HTTP_422_UNPROCESSABLE_CONTENT,
            "요청 데이터가 올바르지 않습니다",
            "VALIDATION_ERROR",
            errors=errors_map,
        )
        
    # 3) 예상치 못한 일반 서버 오류 (500)
    @app.exception_handler(Exception)
    async def unhandled_exception_handler(
        request : Request, 
        exc : Exception
    ) -> JSONResponse : 

        return _error_response(
            request,
            status.HTTP_500_INTERNAL_SERVER_ERROR,
            "서버 내부 오류가 발생했습니다",
            "INTERNAL_SERVER_ERROR",
            is_unexpected=True
        )