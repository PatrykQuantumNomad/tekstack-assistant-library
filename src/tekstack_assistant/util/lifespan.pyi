from ..dao.redis_dao_factory_async import AsyncRedisDAOFactory as AsyncRedisDAOFactory
from fastapi import FastAPI as FastAPI

async def lifespan(app: FastAPI): ...
