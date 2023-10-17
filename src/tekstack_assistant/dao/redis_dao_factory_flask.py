"""
This module provides a factory class for managing Redis Data Access Objects (DAOs)
using Flask application configurations. It extends the base RedisDAOFactory to
utilize Flask-specific configurations.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""
from typing import Any, Dict, Optional, Union

from flask import Flask
from werkzeug.local import LocalProxy

from ..util.flask_utils import get_config_value
from .redis_dao import RedisDAO
from .redis_dao_factory import RedisDAOFactory
from .redis_dao_json import JSONRedisDAO
from .redis_dao_search import SearchRedisDAO


class FlaskRedisDAOFactory(RedisDAOFactory):
    """
    Factory class for managing RedisDAO, JSONRedisDAO, and SearchRedisDAO creation
    using Flask application configurations.

    This class extends the base RedisDAOFactory to utilize Flask-specific configurations.
    """

    @classmethod
    def _create_dao_from_config(
        cls, dao_type: str, config: Dict[str, Any], search_index_name: Optional[str] = None
    ) -> Union[RedisDAO, JSONRedisDAO, SearchRedisDAO]:
        """
        Create and return a DAO object using the provided configuration.

        Args:
            dao_type (str): The type of DAO to create.
                Valid values are 'redis', 'json', and 'search'.
            config (Dict[str, Any]): Configuration dictionary with Redis connection details.
            search_index_name (Optional[str]): The name of the index used by the Search client.
                If not provided, the Search client will not be initialized.

        Returns:
            Union[RedisDAO, JSONRedisDAO, SearchRedisDAO]: DAO object based on the specified type.
        """
        max_connections = config["REDIS_MAX_CONNECTIONS"]
        host = config["REDIS_HOST"]
        port = config["REDIS_PORT"]
        db = config["REDIS_DB"]
        password = config["REDIS_PASSWORD"]

        connection_pool = cls.get_connection_pool(host, port, db, password, max_connections)

        return super()._choose_dao(dao_type, connection_pool, search_index_name)

    @staticmethod
    def _create_config_from_flask(app: LocalProxy[Flask]) -> Dict[str, Any]:
        """
        Extract and return a configuration dictionary from a Flask application.

        Args:
            app (LocalProxy[Flask]): The Flask application or a proxy to it.

        Returns:
            Dict[str, Any]: Configuration dictionary with Redis connection details.

        Raises:
            ValueError: If a required configuration value is missing.
        """
        config: Dict[str, Any] = {
            "REDIS_MAX_CONNECTIONS": get_config_value(app.config, "REDIS_MAX_CONNECTIONS", int),
            "REDIS_HOST": get_config_value(app.config, "REDIS_HOST", str),
            "REDIS_PORT": get_config_value(app.config, "REDIS_PORT", int),
            "REDIS_DB": get_config_value(app.config, "REDIS_DB", int),
            "REDIS_PASSWORD": get_config_value(app.config, "REDIS_PASSWORD", str),
        }

        # Validate the extracted configuration values
        for key, value in config.items():
            if value is None:
                raise ValueError(f"Missing configuration value for {key}")

        return config

    @staticmethod
    def create_redis_dao_for_flask(
        app: LocalProxy[Flask], dao_type: str = "redis", search_index_name: Optional[str] = None
    ) -> Union[RedisDAO, JSONRedisDAO, SearchRedisDAO]:
        """
        Create and return a RedisDAO object using the Flask app's configuration.

        Args:
            app (LocalProxy[Flask]): The Flask application or a proxy to it.
            dao_type (str): The type of DAO to create.
                Valid values are 'redis', 'json', and 'search'.
        Returns:
            Union[RedisDAO, JSONRedisDAO, SearchRedisDAO]: DAO object based on the specified type.
        """
        config: Dict[str, Any] = FlaskRedisDAOFactory._create_config_from_flask(app)
        return FlaskRedisDAOFactory._create_dao_from_config(dao_type, config, search_index_name)
