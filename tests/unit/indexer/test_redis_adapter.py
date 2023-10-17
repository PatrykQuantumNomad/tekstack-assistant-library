from unittest.mock import AsyncMock, MagicMock

import pytest
from pytest_mock import MockerFixture

from src.tekstack_assistant.dao.redis_dao_search_async import AsyncSearchRedisDAO
from src.tekstack_assistant.job.indexer.vector.redis_adapter import RedisAdapter
from src.tekstack_assistant.model.index import Vector

# Sample data for testing
SAMPLE_VECTORS = [
    Vector(index_id="1", embedding=[0.1, 0.2], metadata={"name": "sample1"}),
    Vector(index_id="2", embedding=[0.3, 0.4], metadata={"name": "sample2"}),
]


@pytest.fixture
def mock_redis_dao(mocker: MockerFixture) -> MagicMock:
    """Mock the AsyncSearchRedisDAO object."""
    return mocker.MagicMock(spec=AsyncSearchRedisDAO)


@pytest.fixture
def redis_adapter(mock_redis_dao: MagicMock) -> RedisAdapter:
    """Fixture to create a RedisAdapter instance."""
    return RedisAdapter(redis_dao=mock_redis_dao)


@pytest.mark.asyncio
async def test_setup(redis_adapter: RedisAdapter, mocker: MockerFixture):
    """Test the setup method of RedisAdapter."""
    mocker.patch.object(redis_adapter, "_generate_redis_fields", return_value=[])
    mocker.patch.object(redis_adapter, "_create_index")
    await redis_adapter.setup()
    redis_adapter._generate_redis_fields.assert_called_once()
    redis_adapter._create_index.assert_called_once_with([])


@pytest.mark.asyncio
async def test_add_vectors(redis_adapter: RedisAdapter, mocker: MockerFixture):
    """Test adding vectors to Redis."""
    mock_pipeline = mocker.MagicMock()
    redis_adapter.redis_dao.search_client.pipeline.return_value.__aenter__.return_value = (
        mock_pipeline
    )

    mocker.patch.object(
        redis_adapter, "_create_key_and_data", side_effect=[("key1", {}), ("key2", {})]
    )

    # Mock the asynchronous execute method
    mock_pipeline.execute = AsyncMock(return_value=[5, 5])

    await redis_adapter.add_vectors(SAMPLE_VECTORS)

    mock_pipeline.hset.assert_has_calls(
        [mocker.call("key1", mapping={}), mocker.call("key2", mapping={})]
    )
    mock_pipeline.execute.assert_called_once()


def test_generate_redis_fields(redis_adapter: RedisAdapter):
    """Test the _generate_redis_fields method of RedisAdapter."""
    fields = redis_adapter._generate_redis_fields()
    assert RedisAdapter.VECTOR_FIELD_NAME in [field.name for field in fields]


def test_create_key_and_data(redis_adapter: RedisAdapter):
    """Test the _create_key_and_data method of RedisAdapter."""
    vector = Vector(index_id="1", embedding=[0.1, 0.2], metadata={"name": "sample1"})
    key, data = redis_adapter._create_key_and_data(vector)
    assert key == f"{RedisAdapter.PREFIX}1"
    assert RedisAdapter.VECTOR_FIELD_NAME in data
    assert data["name"] == "sample1"
