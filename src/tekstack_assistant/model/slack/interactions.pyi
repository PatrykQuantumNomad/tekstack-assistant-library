from ...flask.routes.slack.schema.slack_interactions import ActionBlockTextSchema as ActionBlockTextSchema, ActionButtonSchema as ActionButtonSchema, ActionsSchema as ActionsSchema, ActionsTextSchema as ActionsTextSchema, BlockSchema as BlockSchema, ChannelSchema as ChannelSchema, ContainerSchema as ContainerSchema, InteractionSchema as InteractionSchema, MessageSchema as MessageSchema, SectionBlockTextSchema as SectionBlockTextSchema, TeamSchema as TeamSchema, UserSchema as UserSchema
from ..schema_factory import BaseModel as BaseModel, register_class as register_class
from dataclasses import dataclass
from typing import Optional

@dataclass
class User(BaseModel):
    id: str
    username: str
    name: str
    team_id: str
    def __init__(self, *selfidusernamenameteam_id_, id, username, name, team_id, **selfidusernamenameteam_id__) -> None: ...

@dataclass
class Container(BaseModel):
    type: str
    message_ts: str
    channel_id: str
    is_ephemeral: bool
    thread_ts: str
    def __init__(self, *selftypemessage_tschannel_idis_ephemeralthread_ts_, type, message_ts, channel_id, is_ephemeral, thread_ts, **selftypemessage_tschannel_idis_ephemeralthread_ts__) -> None: ...

@dataclass
class Team(BaseModel):
    id: str
    domain: str
    def __init__(self, *selfiddomain_, id, domain, **selfiddomain__) -> None: ...

@dataclass
class Channel(BaseModel):
    id: str
    name: str
    def __init__(self, *selfidname_, id, name, **selfidname__) -> None: ...

@dataclass
class ActionsText(BaseModel):
    type: str
    text: str
    emoji: Optional[bool] = ...
    def __init__(self, *selftypetextemoji_, type, text, emoji, **selftypetextemoji__) -> None: ...

@dataclass
class Action(BaseModel):
    action_id: str
    block_id: str
    text: ActionsText
    value: str
    type: str
    action_ts: str
    style: Optional[str] = ...
    def __init__(self, *selfaction_idblock_idtextvaluetypeaction_tsstyle_, action_id, block_id, text, value, type, action_ts, style, **selfaction_idblock_idtextvaluetypeaction_tsstyle__) -> None: ...

@dataclass
class SectionBlockText(BaseModel):
    type: str
    text: str
    verbatim: bool
    def __init__(self, *selftypetextverbatim_, type, text, verbatim, **selftypetextverbatim__) -> None: ...

@dataclass
class ActionBlockText(BaseModel):
    type: str
    text: str
    emoji: Optional[bool] = ...
    def __init__(self, *selftypetextemoji_, type, text, emoji, **selftypetextemoji__) -> None: ...

@dataclass
class ActionButton(BaseModel):
    type: str
    action_id: str
    text: ActionBlockText
    value: str
    style: Optional[str] = ...
    def __init__(self, *selftypeaction_idtextvaluestyle_, type, action_id, text, value, style, **selftypeaction_idtextvaluestyle__) -> None: ...

@dataclass
class Block(BaseModel):
    type: str
    block_id: str
    text: Optional[SectionBlockText] = ...
    elements: Optional[list[ActionButton]] = ...
    def __init__(self, *selftypeblock_idtextelements_, type, block_id, text, elements, **selftypeblock_idtextelements__) -> None: ...

@dataclass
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
    def __init__(self, *selfbot_idtypetextusertsapp_idblocksteamthread_tsparent_user_id_, bot_id, type, text, user, ts, app_id, blocks, team, thread_ts, parent_user_id, **selfbot_idtypetextusertsapp_idblocksteamthread_tsparent_user_id__) -> None: ...

@dataclass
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
    actions: list[Action] = ...
    def __post_init__(self) -> None: ...
    def __init__(self, *selftypeuserapi_app_idtokencontainertrigger_idteamis_enterprise_installchannelmessageresponse_urlactions_, type, user, api_app_id, token, container, trigger_id, team, is_enterprise_install, channel, message, response_url, actions, **selftypeuserapi_app_idtokencontainertrigger_idteamis_enterprise_installchannelmessageresponse_urlactions__) -> None: ...
