"""
<애플리케이션 전역 PostgreSQL 연결 풀 및 체크포인터 관리>

- psycopg 비동기 연결 풀(AsyncConnectionPool) 수명주기 관리
- 서버 기동 시 LangGraph 상태 저장용 체크포인트 테이블 자동 생성(setup)

구성 :
- (class) DatabaseManager
    1) initialize()
        : PostgreSQL 연결 풀 오픈 및 AsyncPostgresSaver 테이블 셋업
    2) close()
        : 서버 종료 시 연결 풀 안전 종료
    3) get_checkpointer(conn)
        : AsyncPostgresSaver 인스턴스 반환 (conn 미지정 시 self.pool 사용)
- (var) db_manager
    : 전역에서 공유하는 DatabaseManager 싱글톤 인스턴스
"""

from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from psycopg_pool import AsyncConnectionPool
from my_agent_practice.shared.core.config import settings
from my_agent_practice.shared.core.logger import get_logger

logger = get_logger(__file__)

class DatabaseManager :

    def __init__(self) :
        # postgresql+psycopg:// DSN(Data Source Name)을 psycopg 기본 postgresql:// 형식으로 정규화
        # 파이썬에서 PostgreSQL에 접속하는 도구마다 주소 표기법이 살짝 달라서 넣어 두는 안전장치
        self.db_url : str = settings.DATABASE_URL.replace(
            "postgresql+psycopg://",
            "postgresql://"
        )
        self.pool : AsyncConnectionPool | None=None


    async def initialize(self) -> None :
        logger.info("[DB] 전역 PostgreSQL 풀 초기화 시작")
        self.pool = AsyncConnectionPool(
            conninfo=self.db_url,
            max_size=20, # DB로 연결하는 통로(커넥션)를 동시에 최대 20개까지만 오픈
            open=False,  # 최신 psycopg_pool 경고 방지
            kwargs={"autocommit" : True}, # DB 연결이 만들어질 때마다 자동 저장
        )
        
        await self.pool.open() # 아래 open()으로 명시적 오픈

        # 체크포인트 저장용 테이블 자동 생성 ()
        async with self.pool.connection() as conn :
            saver = AsyncPostgresSaver(conn)
            await saver.setup()

        logger.info("[DB] AsyncPostgresSaver 테이블 셋업 완료")


    async def close(self) -> None :
        if self.pool : 
            await self.pool.close()
            logger.info("[DB] 전역 PostgreSQL 풀 종료 완료")


    def get_checkpointer(self, conn=None) -> AsyncPostgresSaver :

        # conn을 안 넘기면 알아서 self.pool 사용
        target = conn or self.pool

        if target is None :
            raise RuntimeError("DB 풀이 초기화되지 않았습니다 initialize()를 먼저 호출하세요")

        return AsyncPostgresSaver(target)

db_manager = DatabaseManager()