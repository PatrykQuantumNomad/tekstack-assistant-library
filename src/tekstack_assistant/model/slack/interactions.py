"""
This module defines the data classes that represent the various entities involved in an Interaction.

These data classes are used throughout the application to handle and manipulate Interaction data
in a structured manner. They represent the underlying business objects and are primarily used in
the service and business logic layers of the application.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""

from dataclasses import dataclass, field
from typing import Optional

from ...flask.routes.slack.schema.slack_interactions import (
    ActionBlockTextSchema,
    ActionButtonSchema,
    ActionsSchema,
    ActionsTextSchema,
    BlockSchema,
    ChannelSchema,
    ContainerSchema,
    InteractionSchema,
    MessageSchema,
    SectionBlockTextSchema,
    TeamSchema,
    UserSchema,
)
from ..schema_factory import BaseModel, register_class


@register_class(UserSchema)
@dataclass
class User(BaseModel):
    """Represents a Slack User."""

    id: str
    username: str
    name: str
    team_id: str


@register_class(ContainerSchema)
@dataclass
class Container(BaseModel):
    """Represents a Slack Container of the interaction."""

    type: str
    message_ts: str
    channel_id: str
    is_ephemeral: bool
    thread_ts: str


@register_class(TeamSchema)
@dataclass
class Team(BaseModel):
    """Represents a Slack Team."""

    id: str
    domain: str


@register_class(ChannelSchema)
@dataclass
class Channel(BaseModel):
    """Represents a Slack Channel."""

    id: str
    name: str


@register_class(ActionsTextSchema)
@dataclass
class ActionsText(BaseModel):
    """Represents a Slack Actions Text."""

    type: str
    text: str
    emoji: Optional[bool] = None


@register_class(ActionsSchema)
@dataclass
class Action(BaseModel):
    """Represents a Slack Actions."""

    action_id: str
    block_id: str
    text: ActionsText
    value: str
    type: str
    action_ts: str
    style: Optional[str] = None


@register_class(SectionBlockTextSchema)
@dataclass
class SectionBlockText(BaseModel):
    """Represents a Slack Section Block Text."""

    type: str
    text: str
    verbatim: bool


@register_class(ActionBlockTextSchema)
@dataclass
class ActionBlockText(BaseModel):
    """Represents a Slack Action Block Text."""

    type: str
    text: str
    emoji: Optional[bool] = None


@register_class(ActionButtonSchema)
@dataclass
class ActionButton(BaseModel):
    """Represents a Slack Action Button."""

    type: str
    action_id: str
    text: ActionBlockText
    value: str
    style: Optional[str] = None


@register_class(BlockSchema)
@dataclass
class Block(BaseModel):
    """Represents a Slack Block in a Message."""

    type: str
    block_id: str
    text: Optional[SectionBlockText] = None
    elements: Optional[list[ActionButton]] = None


@register_class(MessageSchema)
@dataclass
class Message(BaseModel):
    """Represents a Slack Message."""

    bot_id: str
    type: str
    text: str
    user: str
    ts: str
    app_id: str
    blocks: list[Block]
    team: str
    thread_ts: str
    parent_user_id: str


@register_class(InteractionSchema)
@dataclass
class Interaction(BaseModel):
    """Represents a Slack Interaction."""

    type: str
    user: User
    api_app_id: str
    token: str
    container: Container
    trigger_id: str
    team: Team
    is_enterprise_install: bool
    channel: Channel
    message: Message
    response_url: str
    actions: list[Action] = field(default_factory=list)

    def __post_init__(self):
        """Post-initialization method to validate Interaction object properties.

        Raises:
            ValueError: If `actions` is empty or None.
            ValueError: If `response_url` is empty or None.
            ValueError: If `message` is None.
        """
        if not self.actions:
            raise ValueError("actions cannot be None or an empty list")

        if not self.response_url:
            raise ValueError("response_url cannot be None or an empty string")

        if self.message is None:  # type: ignore
            raise ValueError("message cannot be None")
