"""
This module provides middleware functions and event handlers for Slack interactions.


Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""
import json
from typing import Any, Awaitable, Callable, Dict

from slack_bolt.async_app import AsyncApp, AsyncSay

from ..util.logger import AppLogger


class SlackEventHandlers:
    """Encapsulates middleware and event handlers for Slack interactions.

    Attributes:
        slack_app (AsyncApp): The Slack app instance.

    Methods:
        __init__(slack_app: AsyncApp): Initializes a new SlackEventHandlers instance.
    """

    def __init__(self, slack_app: AsyncApp):
        """
        Initializes a new SlackEventHandlers instance.

        Args:
            slack_app (AsyncApp): The Slack app instance from `SlackRoutes`.
        """
        self.slack_app = slack_app
        self._configure_middleware()
        self._configure_event_handlers()

    def _configure_middleware(self):
        """Configures the middleware for the Slack app."""

        @self.slack_app.middleware
        async def log_request(body: Dict[str, Any], next_: Callable[[], Awaitable[None]]):
            """
            Middleware to log Slack requests.

            Args:
                body (Dict[str, Any]): Slack request body.
                next_ (Callable[[], Awaitable[None]]): Next middleware or handler to call.
            """
            AppLogger.debug(json.dumps(body))
            return await next_()

    def _configure_event_handlers(self):
        """Configures the event handlers for the Slack app."""

        @self.slack_app.error
        async def global_error_handler(error: Exception, body: Dict[str, Any], say: AsyncSay):
            """
            Global error handler.

            Args:
                error (Exception): The raised exception.
                body (Dict[str, Any]): Slack request body.
                say (AsyncSay): Slack say function to send messages.
            """
            # log the error
            AppLogger.get_logger().exception(error)

            # Retrieve thread identifier
            event = body["event"]
            thread_ts = event.get("thread_ts", None) or event["ts"]

            # Check if the error has specific attributes like 'description' and 'status_code'
            description = getattr(error, "description", None)

            # Construct the error message
            if description:
                error_message = f"Something went wrong. Description: {description}"
            else:
                error_type = type(error).__name__
                error_summary = str(error)
                error_message = (
                    f"Something went wrong. Error type: {error_type}."
                    f"Error details: {error_summary}."
                )

            # Response to a specific thread with the error message
            await say(text=error_message, thread_ts=thread_ts)
