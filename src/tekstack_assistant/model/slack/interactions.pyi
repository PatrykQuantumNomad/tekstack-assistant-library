from ...flask.routes.slack.schema.slack_interactions import ActionBlockTextSchema as ActionBlockTextSchema, ActionButtonSchema as ActionButtonSchema, ActionsSchema as ActionsSchema, ActionsTextSchema as ActionsTextSchema, BlockSchema as BlockSchema, ChannelSchema as ChannelSchema, ContainerSchema as ContainerSchema, InteractionSchema as InteractionSchema, MessageSchema as MessageSchema, SectionBlockTextSchema as SectionBlockTextSchema, TeamSchema as TeamSchema, UserSchema as UserSchema
from ..schema_factory import BaseModel as BaseModel, register_class as register_class
from typing import Optional

class User(BaseModel):
    id: str
    username: str
    name: str
    team_id: str
    def __init__(self, *, id, username, name, team_id, **) -> None: ...

class Container(BaseModel):
    type: str
    message_ts: str
    channel_id: str
    is_ephemeral: bool
    thread_ts: str
    def __init__(self, *, type, message_ts, channel_id, is_ephemeral, thread_ts, **) -> None: ...

class Team(BaseModel):
    id: str
    domain: str
    def __init__(self, *, id, domain, **) -> None: ...

class Channel(BaseModel):
    id: str
    name: str
    def __init__(self, *, id, name, **) -> None: ...

class ActionsText(BaseModel):
    type: str
    text: str
    emoji: Optional[bool]
    def __init__(self, *, type, text, emoji, **) -> None: ...

class Action(BaseModel):
    action_id: str
    block_id: str
    text: ActionsText
    value: str
    type: str
    action_ts: str
    style: Optional[str]
    def __init__(self, *, action_id, block_id, text, value, type, action_ts, style, **) -> None: ...

class SectionBlockText(BaseModel):
    type: str
    text: str
    verbatim: bool
    def __init__(self, *, type, text, verbatim, **) -> None: ...

class ActionBlockText(BaseModel):
    type: str
    text: str
    emoji: Optional[bool]
    def __init__(self, *, type, text, emoji, **) -> None: ...

class ActionButton(BaseModel):
    type: str
    action_id: str
    text: ActionBlockText
    value: str
    style: Optional[str]
    def __init__(self, *, type, action_id, text, value, style, **) -> None: ...

class Block(BaseModel):
    type: str
    block_id: str
    text: Optional[SectionBlockText]
    elements: Optional[list[ActionButton]]
    def __init__(self, *, type, block_id, text, elements, **) -> None: ...

class Message(BaseModel):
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
    def __init__(self, *, bot_id, type, text, user, ts, app_id, blocks, team, thread_ts, parent_user_id, **) -> None: ...

class Interaction(BaseModel):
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
    actions: list[Action]
    def __post_init__(self) -> None: ...
    def __init__(self, *, type, user, api_app_id, token, container, trigger_id, team, is_enterprise_install, channel, message, response_url, actions, **) -> None: ...
