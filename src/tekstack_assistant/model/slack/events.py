"""
Business Model Classes for Processing Slack Events

This module contains dataclasses that represent the business models for processing
Slack events. These models are derived from the schema classes used for data validation
and deserialization of Slack event payloads.

Each model inherits from the abstract class `BaseModel`, ensuring a consistent interface
across all models. These models can be used throughout the application to represent
and manipulate Slack event data in a type-safe manner.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""
import re
from dataclasses import dataclass, field
from typing import Optional

from ...exception.custom_exceptions import SlackServiceError
from ...flask.routes.slack.schema.slack_event import (
    AuthorizationSchema,
    BotProfileSchema,
    EventPayloadSchema,
    EventSchema,
    UrlVerificationPayloadSchema,
)
from ..schema_factory import BaseModel, register_class


@register_class(AuthorizationSchema)
@dataclass
class Authorization(BaseModel):
    """Represents the authorization payload for a Slack event."""

    team_id: str
    user_id: str
    is_bot: bool
    is_enterprise_install: bool
    enterprise_id: Optional[str] = None


@register_class(BotProfileSchema)
@dataclass
class BotProfile(BaseModel):
    """Represents the bot profile payload for a Slack event."""

    id: str
    deleted: bool
    name: str
    updated: int
    app_id: str
    team_id: str


@register_class(EventSchema)
@dataclass
class Event(BaseModel):
    """Represents the event payload for a Slack event."""

    type: str
    channel: str
    client_msg_id: Optional[str] = None
    text: Optional[str] = None
    user: Optional[str] = None
    ts: Optional[str] = None
    team: Optional[str] = None
    bot_profile: Optional[BotProfile] = None
    event_ts: Optional[str] = None
    channel_type: Optional[str] = None


@register_class(UrlVerificationPayloadSchema)
@dataclass
class UrlVerificationPayload(BaseModel):
    """Represents the url verification payload for a Slack event."""

    token: str
    type: str
    challenge: str


@register_class(EventPayloadSchema)
@dataclass
class EventPayload(BaseModel):
    """Represents the event payload for a Slack event."""

    token: str
    type: str
    team_id: str
    context_team_id: str
    api_app_id: str
    event_id: str
    event_time: int
    event: Event
    context_enterprise_id: Optional[str] = None
    authorizations: list[Authorization] = field(default_factory=list)

    def is_bot_event(self) -> bool:
        """Check if the event is from a bot.
        Looking for a direct mention in the message text.

        Returns:
            bool: True if the event is from a bot, False otherwise.
        """
        if len(self.authorizations) > 0:
            authorization: Authorization = self.authorizations[0]
            user_id: str = authorization.user_id
            if user_id:
                direct_mention = re.compile(f"^<@{user_id}>", re.IGNORECASE)
                if self.event.text is not None and direct_mention.match(self.event.text):
                    return True

        return False

    def remove_bot_from_prompt(self) -> str:
        """Remove bot string from the given prompt.

        The function uses regular expressions to replace the bot string,
        which is in the format <@...>, with an empty string. Only the
        match at the beginning of the string is removed.

        Args:
            prompt (Optional[str]): The input string from which to remove the bot string.

        Returns:
            str: The string after removing the bot string. If the input is None,
            it returns an empty string.

        Raises:
            SlackServiceError: If the prompt is none.
        """
        # Use regular expression to remove the bot string
        if self.event.text is not None:
            return re.sub(r"^<@.*?>", "", self.event.text).strip()

        raise SlackServiceError("Text is missing.")
