from fastapi import APIRouter


def get_ping_router() -> APIRouter:
    router = APIRouter()

    @router.get("/ping")
    async def ping() -> str:
        return "pong"

    return router
