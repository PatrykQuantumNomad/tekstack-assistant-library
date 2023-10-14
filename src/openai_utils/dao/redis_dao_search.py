"""
This module provides a Data Access Object (DAO) for managing interactions
with Redis using the Redis Search module.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""
from typing import Any, Dict, Optional, Union

from redis import ConnectionPool, Redis
from redis.commands.search import Search
from redis.commands.search.field import Field
from redis.commands.search.indexDefinition import IndexDefinition
from redis.commands.search.query import Query
from redis.commands.search.result import Result
from redis.exceptions import ResponseError


class SearchRedisDAO:
    """DAO class for managing Redis search interactions.

    This class provides methods to interact with a Redis database using the Redis Search module,
    including creating, querying, and managing search indexes.

    Attributes:
        client (Redis): The Redis client instance.
        _search_client (Optional[Search]): The Redis Search client instance.
        _search_index_name (Optional[str]): The name of the search index.
    """

    def __init__(self, connection_pool: ConnectionPool, search_index_name: str):
        """
        Initialize the Redis Search DAO with a connection pool and an optional search index name.

        Args:
            connection_pool (ConnectionPool): The connection pool to use with the Redis client.
            search_index_name (str): The name of the index used by the Search client.
        """
        self.client = Redis(connection_pool=connection_pool)

        if search_index_name is None:  # type: ignore
            raise ValueError("Search index name required.")

        self._search_client = self.client.ft(search_index_name)
        self._search_index_name = search_index_name

    @property
    def search_client(self) -> Search:
        """
        Get the Search client from the Redis client.

        Returns:
            Search: The Search client from the Redis client.
        """
        return self._search_client

    @property
    def search_index_name(self) -> str:
        """
        Get the name of the index used by the Search client.

        Returns:
            str: The name of the index used by the Search client.
        """
        return self._search_index_name

    def index_info(self) -> dict[str, Any]:
        """Get information about the search index.

        Returns:
            dict[str, Any]: A dictionary containing information about the search index.
        """
        return self.search_client.info()

    def index_drop(self, delete_documents: bool = False) -> bool:
        """
        Drops the search index associated with the client.

        Args:
            delete_documents (bool, optional): If set to True, all the documents that are indexed
            are deleted along with the index. If set to False, only the index is deleted,
            not the documents. Defaults to False.

        Returns:
            bool: True if the operation was successful, False otherwise.

        Raises:
            RedisError: If there is any problem in dropping the index.

        Note:
            If you drop an index with delete_documents=False, you can recreate
            the index and reindex the
            existing documents. If delete_documents=True, you will need to add
            all the documents back to Redis.
        """
        return self.search_client.dropindex(delete_documents=delete_documents)

    def index_exists(self) -> bool:
        """
        Checks if the index exists in Redis.

        Returns:
            bool: True if the index exists, False otherwise.
        """
        try:
            self.index_info()
            return True
        except ResponseError:
            return False

    def index_create(
        self,
        fields: list[Field],
        definition: Optional[IndexDefinition] = None,
    ) -> bool:
        """
        Create an index in Redis.

        Args:
            fields (list[Union[TextField, NumericField,VectorField]]): List of TextField
                or NumericField objects.
            definition (bool, optional): Index definition. Defaults to None.
        Returns:
            None
        """
        return self.search_client.create_index(
            fields,
            definition=definition,
        )

    def index_search(
        self,
        query: Union[str, Query],
        query_params: Optional[dict[str, Union[str, int, float]]] = None,
    ) -> Result:
        """
        Executes a search query on the search index and returns the result.

        Args:
            query (Union[str, Query]): The search query. This can be a string or a Query object.
            query_params (Optional[dict[str, Union[str, int, float]]], optional): Additional
                parameters for the query. This can include parameters such as 'page_size',
                'current_page', etc. Defaults to None.

        Returns:
            Result: The result of the search query.
        """
        return self.search_client.search(query, query_params)

    def list_indexes(self) -> list[str]:
        """
        List all the indexes present in the Redis instance.

        Returns:
            list[str]: A list of index names.
        """
        return self.client.execute_command("FT._LIST")

    def add_document(self, doc_id: str, fields: Dict[str, Any]) -> bool:
        """
        Adds a document to the search index.

        Args:
            doc_id (str): The unique identifier for the document.
            fields (Dict[str, Any]): The fields of the document.

        Returns:
            bool: True if the document was added successfully, False otherwise.
        """
        try:
            # Use the hset method to add the document as a hash to Redis
            result = self.client.hset(doc_id, mapping=fields)

            # The hset method returns the number of fields that were added.
            # If this number is greater than 0, it means the document was added successfully.
            return result > 0
        except ResponseError as e:
            # Handle specific errors if needed, or log them
            print(f"Error adding document: {e}")
            return False

    def batch_indexer(self, chunk_size: int = 1000) -> Search.BatchIndexer:
        """
        Index a chunk of documents in batches.

        Args:
            chunk_size (int, optional): The number of documents to index in each batch. Defaults to 1000.

        Returns:
            Search.BatchIndexer: The batch indexer instance.
        """
        return self.search_client.batch_indexer(chunk_size=chunk_size)
