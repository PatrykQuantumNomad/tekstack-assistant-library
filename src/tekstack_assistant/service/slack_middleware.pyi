import abc
from .slack_middleware_common_service import MiddlewareCommonService as MiddlewareCommonService
from _typeshed import Incomplete
from abc import ABC
from slack_bolt.async_app import AsyncApp as AsyncApp

class SlackMiddleware(ABC, metaclass=abc.ABCMeta):
    slack_app: Incomplete
    def __init__(self, slack_app: AsyncApp) -> None: ...
