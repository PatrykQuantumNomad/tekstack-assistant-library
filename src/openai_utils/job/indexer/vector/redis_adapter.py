from ....model.index import Vector
from .indexer import BaseVectorDatabase


class RedisAdapter(BaseVectorDatabase):
    """Adapter for Redis as a vector database.

    Attributes:
        redis_client (Any): The Redis client instance.
    """

    def __init__(self, redis_client: Any):
        """Initialize the Redis adapter.

        Args:
            redis_client (Any): The Redis client instance.
        """
        self.redis_client = redis_client

    def add_vector(self, vector: Vector):
        """Add a vector to the Redis database.

        Args:
            vector (Vector): The vector to add.
        """
        serialized_data = json.dumps({"embedding": vector.embedding, "metadata": vector.metadata})
        self.redis_client.set(vector.vector_id, serialized_data)

    def search_vector(self, text: str) -> List[Vector]:
        """Search for vectors in the Redis database.

        Args:
            text (str): The query text.

        Returns:
            List[Vector]: List of matching vectors.
        """
        serialized_data = self.redis_client.get(text)
        if not serialized_data:
            return []
        data = json.loads(serialized_data)
        return [Vector(vector_id=text, embedding=data["embedding"], metadata=data["metadata"])]
