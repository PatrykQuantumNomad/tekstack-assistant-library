"""
Integration Tests for SearchRedisDAO using a local Redis container.

This module contains integration tests for the SearchRedisDAO class. 
It uses the testcontainers library to spin up a local Redis instance
inside a Docker container.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""
from typing import Any, Dict

import pytest
from pytest import FixtureRequest
from redis.commands.search.field import NumericField, TextField
from testcontainers.redis import RedisContainer

from src.openai_utils.dao.redis_dao_factory import RedisDAOFactory
from src.openai_utils.dao.redis_dao_search import SearchRedisDAO


@pytest.fixture(scope="function")
def search_redis_dao(request: FixtureRequest, redis_container: RedisContainer) -> SearchRedisDAO:
    """Fixture to provide SearchRedisDAO object."""

    # Generate a unique index name based on the test function's name
    search_index_name = f"index_{request.node.name}"

    # Connection configuration
    host = redis_container.get_container_host_ip()
    port: int = int(redis_container.get_exposed_port(6379))
    db = 0
    password = None  # Assuming no password for the test container
    max_connections = 10  # Arbitrary number, adjust as needed

    # Create the DAO
    dao = RedisDAOFactory.create_redis_dao(
        dao_type="search",
        host=host,
        port=port,
        db=db,
        password=password,
        max_connections=max_connections,
        search_index_name=search_index_name,
    )

    # Assert that the returned DAO is indeed a SearchRedisDAO
    assert isinstance(dao, SearchRedisDAO), "Expected a SearchRedisDAO instance"

    return dao


@pytest.mark.usefixtures("search_redis_dao")
def test_search_redis_add_index(search_redis_dao: SearchRedisDAO):
    """Test SearchRedisDAO add_index functionality."""

    # Define fields for the index
    fields = [TextField("title"), NumericField("price")]

    # Create an index with given fields
    assert search_redis_dao.index_create(fields=fields)

    # Verify if the index has been created
    indices = search_redis_dao.list_indexes()

    # Use the search_index_name attribute of the search_redis_dao to get the index name
    assert search_redis_dao.search_index_name in indices


@pytest.mark.usefixtures("search_redis_dao")
def test_search_redis_search_document(search_redis_dao: SearchRedisDAO):
    """Test SearchRedisDAO search functionality."""

    # Setup query and data
    query = "Test product"
    document: Dict[str, Any] = {"title": "Test product", "price": 19.99}

    # Create an index
    fields = [TextField("title"), NumericField("price")]

    assert search_redis_dao.index_create(fields=fields)

    # Add a document to the index
    search_redis_dao.add_document("doc1", document)

    # Query the index
    result = search_redis_dao.index_search(query)

    assert len(result.docs) == 1
    assert result.docs[0].title == document["title"]
    assert float(result.docs[0].price) == document["price"]


@pytest.mark.usefixtures("search_redis_dao")
def test_search_redis_drop_index(search_redis_dao: SearchRedisDAO):
    """Test SearchRedisDAO drop_index functionality."""

    # Create an index
    fields = [TextField("title"), NumericField("price")]
    assert search_redis_dao.index_create(fields=fields)

    # Drop the index
    assert search_redis_dao.index_drop()

    # Verify if the index has been deleted
    indices = search_redis_dao.list_indexes()
    assert search_redis_dao.search_index_name not in indices


@pytest.mark.usefixtures("search_redis_dao")
def test_search_redis_index_info(search_redis_dao: SearchRedisDAO):
    """Test SearchRedisDAO index_info functionality."""

    # Create an index
    fields = [TextField("title"), NumericField("price")]
    assert search_redis_dao.index_create(fields=fields)

    # Retrieve index info
    info = search_redis_dao.index_info()
    assert "index_name" in info
    assert info["index_name"] == search_redis_dao.search_index_name


@pytest.mark.usefixtures("search_redis_dao")
def test_search_redis_multiple_documents(search_redis_dao: SearchRedisDAO):
    """Test adding and searching multiple documents."""

    # Create an index
    fields = [TextField("title"), NumericField("price")]
    assert search_redis_dao.index_create(fields=fields)

    # Add multiple documents
    documents = [
        {"title": "Product A", "price": 19.99},
        {"title": "Product B", "price": 29.99},
        {"title": "Product C", "price": 39.99},
    ]
    for idx, doc in enumerate(documents, 1):
        search_redis_dao.add_document(f"doc{idx}", doc)

    # Search and verify all documents are returned
    result = search_redis_dao.index_search("Product")
    assert len(result.docs) == 3


@pytest.mark.usefixtures("search_redis_dao")
def test_search_redis_non_existent_document(search_redis_dao: SearchRedisDAO):
    """Test searching for a non-existent document."""

    # Create an index and add a document
    fields = [TextField("title"), NumericField("price")]
    assert search_redis_dao.index_create(fields=fields)
    search_redis_dao.add_document("doc1", {"title": "Existing Product", "price": 19.99})

    # Search for a non-existent document
    result = search_redis_dao.index_search("Non-existent Product")
    assert len(result.docs) == 0


@pytest.mark.usefixtures("search_redis_dao")
def test_search_redis_partial_matches(search_redis_dao: SearchRedisDAO):
    """Test searching with partial matches."""

    # Create an index and add a document
    fields = [TextField("title"), NumericField("price")]
    assert search_redis_dao.index_create(fields=fields)
    search_redis_dao.add_document("doc1", {"title": "Specialized Product", "price": 19.99})

    # Search using a part of the document's content
    result = search_redis_dao.index_search("Special")
    assert len(result.docs) == 1
    assert result.docs[0].title == "Specialized Product"


@pytest.mark.usefixtures("search_redis_dao")
def test_search_redis_update_document(search_redis_dao: SearchRedisDAO):
    """Test updating and searching an updated document."""

    # Create an index and add a document
    fields = [TextField("title"), NumericField("price")]
    assert search_redis_dao.index_create(fields=fields)
    search_redis_dao.add_document("doc1", {"title": "Old Product", "price": 19.99})

    # Update the document
    search_redis_dao.add_document("doc1", {"title": "Updated Product", "price": 29.99})

    # Search and verify the updated document is returned
    result = search_redis_dao.index_search("Updated Product")
    assert len(result.docs) == 1
    assert result.docs[0].title == "Updated Product"
    assert float(result.docs[0].price) == 29.99
