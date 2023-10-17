"""
Description: Unit test for the Config.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""
import logging

import pytest
import tiktoken

from src.tekstack_assistant.job.embeddings.job_config import Config

TEST_ENCODING = tiktoken.get_encoding("cl100k_base")


def test_default_values():
    """Test default configuration values."""
    config = Config(api_key="test_key", url="http://test.url", encoding=TEST_ENCODING)

    assert config.api_key == "test_key"
    assert config.url == "http://test.url"
    assert config.encoding == TEST_ENCODING
    assert config.requests_rate_limit_requests == 300
    assert config.requests_rate_limit_window == 60
    assert config.tokens_rate_limit == 200000
    assert config.tokens_rate_limit_window == 60
    assert config.request_queue_maxsize == 300
    assert config.result_queue_maxsize == 300
    assert config.failed_queue_maxsize == 300
    assert config.retry_queue_maxsize == 300
    assert config.num_workers == 10
    assert config.input_file == "requests.jsonl"
    assert config.output_file == "results.jsonl"
    assert config.max_retries == 3
    assert config.retry_delay == 3
    assert config.logger is None
    assert config.logging_interval == 60


def test_custom_values():
    """Test custom configuration values."""
    custom_logger = logging.getLogger("custom_logger")
    config = Config(
        api_key="custom_key",
        url="http://custom.url",
        encoding=TEST_ENCODING,
        requests_rate_limit_requests=400,
        requests_rate_limit_window=120,
        tokens_rate_limit=250000,
        tokens_rate_limit_window=60,
        request_queue_maxsize=400,
        result_queue_maxsize=400,
        failed_queue_maxsize=400,
        retry_queue_maxsize=400,
        num_workers=15,
        input_file="custom_requests.jsonl",
        output_file="custom_results.jsonl",
        max_retries=5,
        retry_delay=5,
        logger=custom_logger,
        logging_interval=120,
    )

    assert config.api_key == "custom_key"
    assert config.url == "http://custom.url"
    assert config.encoding == TEST_ENCODING
    assert config.requests_rate_limit_requests == 400
    assert config.requests_rate_limit_window == 120
    assert config.tokens_rate_limit == 250000
    assert config.tokens_rate_limit_window == 60
    assert config.request_queue_maxsize == 400
    assert config.result_queue_maxsize == 400
    assert config.failed_queue_maxsize == 400
    assert config.retry_queue_maxsize == 400
    assert config.num_workers == 15
    assert config.input_file == "custom_requests.jsonl"
    assert config.output_file == "custom_results.jsonl"
    assert config.max_retries == 5
    assert config.retry_delay == 5
    assert config.logger == custom_logger
    assert config.logging_interval == 120


def test_invalid_encoding():
    """Test invalid encoding value."""
    with pytest.raises(ValueError):
        Config(api_key="test_key", url="http://test.url", encoding="INVALID_ENCODING")


def test_failed_file_property():
    """Test the failed_file property."""
    config = Config(api_key="test_key", url="http://test.url", encoding=TEST_ENCODING)
    assert config.failed_file == "results.failed.jsonl"

    custom_config = Config(
        api_key="custom_key",
        url="http://custom.url",
        encoding=TEST_ENCODING,
        output_file="custom_results.jsonl",
    )
    assert custom_config.failed_file == "custom_results.failed.jsonl"


def test_validate_file_name_valid():
    """Test the validate_file_name method with valid file names."""
    config = Config(api_key="test_key", url="http://test.url", encoding=TEST_ENCODING)
    # These should not raise any exceptions
    config.validate_file_name("valid.jsonl")
    config.validate_file_name("VALID.JSONL")
    config.validate_file_name("some.path/to/valid_file.jsonl")


def test_validate_file_name_invalid():
    """Test the validate_file_name method with invalid file names."""
    config = Config(api_key="test_key", url="http://test.url", encoding=TEST_ENCODING)
    with pytest.raises(ValueError):
        config.validate_file_name("invalid.txt")
    with pytest.raises(ValueError):
        config.validate_file_name("invalid.json")
    with pytest.raises(ValueError):
        config.validate_file_name("invalid.JSONL.txt")


def test_post_init_validation():
    """Test the __post_init__ validation."""
    # Test invalid logger type
    with pytest.raises(ValueError):
        Config(
            api_key="test_key",
            url="http://test.url",
            encoding=TEST_ENCODING,
            logger="invalid_logger",
        )

    # Test negative values
    with pytest.raises(ValueError):
        Config(
            api_key="test_key",
            url="http://test.url",
            encoding=TEST_ENCODING,
            requests_rate_limit_requests=-1,
        )

    # Test invalid file names
    with pytest.raises(ValueError):
        Config(
            api_key="test_key",
            url="http://test.url",
            encoding=TEST_ENCODING,
            input_file="invalid.txt",
        )
    with pytest.raises(ValueError):
        Config(
            api_key="test_key",
            url="http://test.url",
            encoding=TEST_ENCODING,
            output_file="invalid.txt",
        )


def test_non_string_file_names():
    """Test that file names must be strings."""
    with pytest.raises(TypeError):
        Config(api_key="test_key", url="http://test.url", encoding=TEST_ENCODING, input_file=123)
    with pytest.raises(TypeError):
        Config(api_key="test_key", url="http://test.url", encoding=TEST_ENCODING, output_file=123)


def test_empty_strings():
    """Test that certain attributes cannot be empty strings."""
    with pytest.raises(ValueError):
        Config(api_key="", url="http://test.url", encoding=TEST_ENCODING)
    with pytest.raises(ValueError):
        Config(api_key="test_key", url="", encoding=TEST_ENCODING)
    with pytest.raises(ValueError):
        Config(api_key="test_key", url="http://test.url", encoding=TEST_ENCODING, input_file="")
    with pytest.raises(ValueError):
        Config(api_key="test_key", url="http://test.url", encoding=TEST_ENCODING, output_file="")


def test_non_logger_types():
    """Test that logger must be of type logging.Logger or None."""
    with pytest.raises(ValueError):
        Config(api_key="test_key", url="http://test.url", encoding=TEST_ENCODING, logger=123)
    with pytest.raises(ValueError):
        Config(api_key="test_key", url="http://test.url", encoding=TEST_ENCODING, logger=[])
