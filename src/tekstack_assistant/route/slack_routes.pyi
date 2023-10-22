from ..util.logger import AppLogger as AppLogger
from _typeshed import Incomplete
from fastapi import APIRouter, FastAPI as FastAPI, Request as Request
from slack_bolt.async_app import AsyncApp

class SlackRoutes:
    settings: Incomplete
    slack_app: Incomplete
    app_handler: Incomplete
    router: Incomplete
    def __init__(self, app: FastAPI) -> None: ...
    def get_router(self) -> APIRouter: ...
    def get_slack_app(self) -> AsyncApp: ...
