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
from redis.commands.search.field import NumericField, TextField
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

    def pipeline(
        self,
        transaction: bool = True,
    ):
        """
        Create a new pipeline.

        Args:
            transaction (bool, optional): Whether to use a transaction or not. Defaults to True.

        Returns:
            Redis.pipeline: A new pipeline object.
        """
        return self.client.pipeline(transaction=transaction)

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
        fields: list[Union[TextField, NumericField]],
        no_term_offsets: bool = False,
        no_field_flags: bool = False,
        stopwords: Optional[list[str]] = None,
        max_text_fields: bool = False,
        temporary: Optional[int] = None,
        no_highlight: bool = False,
        no_term_frequencies: bool = False,
        skip_initial_scan: bool = False,
    ) -> bool:
        """
        Create an index in Redis.

        Args:
            fields (list[Union[TextField, NumericField]]): List of TextField
                or NumericField objects.
            no_term_offsets (bool, optional): If True, term offsets will not be saved in the index.
            no_field_flags (bool, optional): If True, field flags that allow searching in specific
                fields will not be saved.
            stopwords (Optional[list[str]], optional): If not None, the index is created with this
                custom stopword list. The list can be empty.
            max_text_fields (bool, optional): If True, indexes will be encoded as if there were
                more than 32 text fields which allows you to add additional fields (beyond 32).
            temporary (Optional[int], optional): Create a lightweight temporary index which will
                expire after the specified period of inactivity (in seconds). The internal idle
                timer is reset whenever the index is searched or added to.
            no_highlight (bool, optional): If True, highlighting support is disabled. Also implied
                by no_term_offsets.
            no_term_frequencies (bool, optional): If True, the term frequencies are not saved
                in the index.
            skip_initial_scan (bool, optional): If True, the initial scan and index is
                not performed.

        Returns:
            None
        """
        return self.search_client.create_index(
            fields,
            no_term_offsets=no_term_offsets,
            no_field_flags=no_field_flags,
            stopwords=stopwords,
            max_text_fields=max_text_fields,
            temporary=temporary,
            no_highlight=no_highlight,
            no_term_frequencies=no_term_frequencies,
            skip_initial_scan=skip_initial_scan,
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
