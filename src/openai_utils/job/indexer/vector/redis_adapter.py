"""
This module provides an adapter for using Redis as a vector database. It facilitates
the creation of an index, addition of vectors.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""
from datetime import datetime
from typing import Any, Dict, List, Tuple

import numpy as np
from redis.commands.search.field import Field, NumericField, TextField, VectorField
from redis.commands.search.indexDefinition import IndexDefinition, IndexType
from redis.exceptions import RedisError

from ....dao.redis_dao_search import SearchRedisDAO
from ....job.embeddings.jsonl_job_schema import ResponseJSONLSchema
from ....model.index import Vector
from ....util.logger import AppLogger
from .indexer import BaseVectorDatabase


class RedisAdapter(BaseVectorDatabase):
    """
    Adapter for Redis as a vector database.

    This class provides methods to set up a Redis database, add vectors.

    Attributes:
        redis_dao (SearchRedisDAO): The Redis client instance.
        vector_dim (int): Length of the vectors.
        distance_metric (str): Distance metric for the vectors.
    """

    VECTOR_FIELD_NAME: str = "content_vector"
    PREFIX: str = datetime.now().strftime("%Y%m%d%H%M%S")

    def __init__(
        self, redis_dao: SearchRedisDAO, vector_dim: int = 1536, distance_metric: str = "COSINE"
    ):
        """
        Initialize the Redis adapter.

        Args:
            redis_dao (SearchRedisDAO): The Redis client instance.
            vector_dim (int, optional): Length of the vectors.
                Defaults to 1536 came from OpenAI documentation.
            distance_metric (str, optional): Distance metric for the vectors. Defaults to "COSINE".
        """
        self.redis_dao = redis_dao
        self.vector_dim = vector_dim
        self.distance_metric = distance_metric

    async def setup(self) -> None:
        """Setup the Redis database by generating fields and creating an index."""
        try:
            redis_fields = self._generate_redis_fields()
            self._create_index(redis_fields)
            AppLogger.info("Redis setup completed successfully.")
        except RedisError as e:
            AppLogger.error(f"Error setting up Redis: {e}")

    def _generate_redis_fields(self) -> List[Field]:
        """
        Generate fields for Redis based on the schema.

        Returns:
            List[Field]: List of fields to be used in Redis.
        """
        schema_fields = ResponseJSONLSchema().fields

        excluded_fields = {"embedding", "row_id"}

        redis_fields: List[Field] = []

        # Add the vector field
        redis_fields.append(
            VectorField(
                self.VECTOR_FIELD_NAME,
                "HNSW",
                {
                    "TYPE": "FLOAT32",
                    "DIM": self.vector_dim,
                    "DISTANCE_METRIC": self.distance_metric,
                },
            )
        )

        # Dynamically create other fields based on the schema
        for key in schema_fields:
            if key in excluded_fields:
                continue
            elif schema_fields[key].__class__.__name__ == "String":
                redis_fields.append(TextField(key))
            elif schema_fields[key].__class__.__name__ == "Integer":
                redis_fields.append(NumericField(key))

        return redis_fields

    def _create_index(self, fields: List[Field]):
        """
        Create a Redis index with the given fields.

        Args:
            fields (List[Field]): Fields to be indexed in Redis.
        """
        self.redis_dao.index_create(
            fields,
            definition=IndexDefinition(prefix=[self.PREFIX], index_type=IndexType.HASH),
        )

    def _create_key_and_data(self, vector: Vector) -> Tuple[str, Dict[str, Any]]:
        """
        Create a unique key for the vector and prepare its metadata for insertion into Redis.

        Args:
            vector (Vector): The vector for which the key and metadata are to be prepared.

        Returns:
            Tuple[str, Dict[str, Any]]:
                - A unique key for the vector.
                - The metadata of the vector with the embedding converted to bytes.
        """
        key = f"{self.PREFIX}:{vector.index_id}"
        vector.metadata[self.VECTOR_FIELD_NAME] = np.array(
            vector.embedding, dtype="float32"
        ).tobytes()
        return key, vector.metadata

    async def add_vectors(self, vectors: List[Vector]) -> None:
        """
        Asynchronously add a list of vectors to the Redis database using a pipeline.

        Args:
            vectors (List[Vector]): The list of vectors to add.
        """
        pipeline = self.redis_dao.client.pipeline()

        for vector in vectors:
            key, metadata = self._create_key_and_data(vector)
            pipeline.hset(key, mapping=metadata)

        try:
            await pipeline.execute()
            AppLogger.info(f"Successfully added {len(vectors)} vectors to Redis.")
        except RedisError as exc:
            AppLogger.error("Error adding vectors to Redis: %s", str(exc))
