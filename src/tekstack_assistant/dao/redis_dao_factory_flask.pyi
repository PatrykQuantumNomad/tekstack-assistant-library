from ..util.flask_utils import get_config_value as get_config_value
from .redis_dao import RedisDAO as RedisDAO
from .redis_dao_factory import RedisDAOFactory as RedisDAOFactory
from .redis_dao_json import JSONRedisDAO as JSONRedisDAO
from .redis_dao_search import SearchRedisDAO as SearchRedisDAO
from flask import Flask as Flask
from typing import Optional, Union
from werkzeug.local import LocalProxy as LocalProxy

class FlaskRedisDAOFactory(RedisDAOFactory):
    @staticmethod
    def create_redis_dao_for_flask(app: LocalProxy[Flask], dao_type: str = ..., search_index_name: Optional[str] = ...) -> Union[RedisDAO, JSONRedisDAO, SearchRedisDAO]: ...
