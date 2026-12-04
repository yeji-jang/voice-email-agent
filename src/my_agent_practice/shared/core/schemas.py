"""
<표준 API 응답 스키마>
- API가 돌려주는 모든 응답을 같은 모양(성공/실패 공통 포맷)으로 맞추는 틀
- APIResponse[T] 제네릭으로 data 안에 들어갈 타입을 API마다 유연하게 지정

구성 :
- (class) APIResponse[T] : 공통 응답 모델 
    - (def) ok 
    : 성공 응답을 간편하게 생성 (success=True, code="OK")
    - (def) fail
    : 실패 응답을 간편하게 생성 (success=False, data=None)
"""

from datetime import datetime, timezone
from typing import Any #Generic, TypeVar
from pydantic import BaseModel, Field


class APIResponse[T](BaseModel) :
    # 응답 상태
    success : bool = Field(
        description="응답 처리 성공 여부 (True / False)"
    )
    code : str | None = Field(
        None, 
        description="비즈니스 식별 코드 (성공 시 OK, 실패 시 에러 코드)"
    )
    message : str | None = Field(
        None,
        description="응답 메시지 (예 : 요청이 성공적으로 처리되었습니다.)"
    )
    errors : dict[str, list[str]] | list[str] | Any | None = Field(
        None, 
        description="응답 실패 시 세부 오류 내용"
    )

    # 응답 데이터 및 시각
    data : T | None = Field(
        None, 
        description="응답 데이터"
    )
    responded_at : datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description="응답 시각(UTC)",
    )


    # 성공했을 때 응답
    @classmethod
    def ok(
        cls,
        data : T | None = None,
        message : str = "요청이 성공적으로 처리되었습니다.",
        code : str = "OK",
    ) -> "APIResponse[T]" :
        return cls(
            success=True, 
            code=code, 
            message=message, 
            errors=None, 
            data=data)


    # 실패했을 때 응답
    @staticmethod
    def fail(
        message : str,
        code : str = "BAD_REQUEST",
        errors: dict[str, list[str]] | list[str] | Any | None = None,
    ) -> "APIResponse[None]" :
        return APIResponse[None](
            success=False, 
            code=code, 
            message=message, 
            errors=errors, 
            data=None)