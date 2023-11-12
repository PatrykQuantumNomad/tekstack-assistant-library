from ...exception.custom_exceptions import SlackServiceError as SlackServiceError
from ...flask.routes.slack.schema.slack_event import AuthorizationSchema as AuthorizationSchema, BotProfileSchema as BotProfileSchema, EventPayloadSchema as EventPayloadSchema, EventSchema as EventSchema, UrlVerificationPayloadSchema as UrlVerificationPayloadSchema
from ..schema_factory import BaseModel as BaseModel, register_class as register_class
from dataclasses import dataclass
from typing import Optional

@dataclass
class Authorization(BaseModel):
    team_id: str
    user_id: str
    is_bot: bool
    is_enterprise_install: bool
    enterprise_id: Optional[str] = ...
    def __init__(self, *selfteam_iduser_idis_botis_enterprise_installenterprise_id_, team_id, user_id, is_bot, is_enterprise_install, enterprise_id, **selfteam_iduser_idis_botis_enterprise_installenterprise_id__) -> None: ...

@dataclass
class BotProfile(BaseModel):
    id: str
    deleted: bool
    name: str
    updated: int
    app_id: str
    team_id: str
    def __init__(self, *selfiddeletednameupdatedapp_idteam_id_, id, deleted, name, updated, app_id, team_id, **selfiddeletednameupdatedapp_idteam_id__) -> None: ...

@dataclass
class Event(BaseModel):
    type: str
    channel: str
    client_msg_id: Optional[str] = ...
    text: Optional[str] = ...
    user: Optional[str] = ...
    ts: Optional[str] = ...
    team: Optional[str] = ...
    bot_profile: Optional[BotProfile] = ...
    event_ts: Optional[str] = ...
    channel_type: Optional[str] = ...
    def __init__(self, *selftypechannelclient_msg_idtextusertsteambot_profileevent_tschannel_type_, type, channel, client_msg_id, text, user, ts, team, bot_profile, event_ts, channel_type, **selftypechannelclient_msg_idtextusertsteambot_profileevent_tschannel_type__) -> None: ...

@dataclass
class UrlVerificationPayload(BaseModel):
    token: str
    type: str
    challenge: str
    def __init__(self, *selftokentypechallenge_, token, type, challenge, **selftokentypechallenge__) -> None: ...

@dataclass
class EventPayload(BaseModel):
    token: str
    type: str
    team_id: str
    context_team_id: str
    api_app_id: str
    event_id: str
    event_time: int
    event: Event
    context_enterprise_id: Optional[str] = ...
    authorizations: list[Authorization] = ...
    def is_bot_event(self) -> bool: ...
    def remove_bot_from_prompt(self) -> str: ...
    def __init__(self, *selftokentypeteam_idcontext_team_idapi_app_idevent_idevent_timeeventcontext_enterprise_idauthorizations_, token, type, team_id, context_team_id, api_app_id, event_id, event_time, event, context_enterprise_id, authorizations, **selftokentypeteam_idcontext_team_idapi_app_idevent_idevent_timeeventcontext_enterprise_idauthorizations__) -> None: ...
