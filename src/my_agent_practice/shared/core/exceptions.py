"""
<전역 예외 계층>

- 도메인/서비스 계층에서 FastAPI(HTTPException)에 의존하지 않고 에러를 표현
- 모든 커스텀 예외는 SharedException을 상속받아 전역 예외 처리기가 일괄 처리

class 구성 :
- SharedException
    : 공통 베이스 예외 (message, status_code, code, errors)
- BadRequestError
    : 잘못된 요청 (400)
- NotFoundError
    : 리소스 없음 — 음성 파일·이력 등 (404)
- WorkflowExecutionError
    : 에이전트 워크플로우 실행 실패 (500)
"""

from fastapi import status

class SharedException[T](Exception) :
    # 애플리케이션 전역 비즈니스 예외 기본 클래스

    def __init__(
            self,
            message : str,
            status_code : int = status.HTTP_400_BAD_REQUEST,
            error_code : str = "BAD_REQUEST",
            errors : T | None=None,
    ) :
        self.message = message
        self.status_code = status_code
        self.error_code = error_code
        self.errors : T | None=errors

        super().__init__(message)


class BadRequestError[T](SharedException[T]) :
    def __init__(
            self,
            message : str = "잘못된 요청입니다",
            error_code : str = "BAD_REQUEST",
            errors : T | None=None,
    ) :
        super().__init__(
            message=message,
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code=error_code,
            errors=errors,
        )


class NotFoundError(SharedException[None]) :
    def __init__(
            self,
            message : str = "찾을 수 없는 리소스입니다",
            error_code : str = "NOT_FOUND"
    ) : 
        super().__init__(
            message=message,
            status_code=status.HTTP_404_NOT_FOUND,
            error_code=error_code,
            errors=None
        )


class WorkflowExecutionError[T](SharedException[T]) :
    def __init__(
            self,
            message : str = "메일 처리 중 오류가 발생했습니다",
            error_code : str = "WORKFLOW_EXECUTION_ERROR",
            errors : T | None=None,
    ) :
        super().__init__(
            message=message,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            error_code=error_code,
            errors=errors
        )