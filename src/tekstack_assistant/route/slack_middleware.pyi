from ..util.logger import AppLogger as AppLogger
from _typeshed import Incomplete
from slack_bolt.async_app import AsyncApp as AsyncApp, AsyncSay as AsyncSay

class SlackEventHandlers:
    slack_app: Incomplete
    def __init__(self, slack_app: AsyncApp) -> None: ...
