"""
Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.

Description: Unit test for the message class.
"""
import pytest
from pytest import fixture

from src.tekstack_assistant.model.message import Message


@fixture
def test_message() -> Message:
    """Creates a new message to be used with tests."""
    return Message("user", "Hello, world!", 1)


def test_create_message(test_message: Message):
    """Test that a message can be created."""

    assert test_message.role == "user"
    assert test_message.content == "Hello, world!"


def test_message_details(test_message: Message):
    """Test that message details can be retrieved."""

    details = test_message.to_dict()
    assert details == {"role": "user", "content": "Hello, world!", "order": 1}


def test_to_dict_without_order(test_message: Message):
    """Test that to_dict() correctly omits 'order' when include_order is False."""

    details = test_message.to_dict(include_order=False)
    assert details == {"role": "user", "content": "Hello, world!"}


def test_from_dict():
    """Test that a Message can be created from a dictionary."""

    data = {"role": "user", "content": "Hello, world!", "order": 1}
    message = Message.from_dict(data)

    assert message.role == data["role"]
    assert message.content == data["content"]
    assert message.order == data["order"]


def test_str(test_message: Message):
    """Test that __str__() returns a correct string representation of the Message."""

    message_str = str(test_message)
    assert message_str == "Message(role=user, content=Hello, world!, order=1)"


def test_from_dict_incorrect_usage():
    """Test that from_dict() raises an error when input dictionary is missing required keys."""

    data_missing_role = {"content": "Hello, world!", "order": 1}
    with pytest.raises(KeyError):
        Message.from_dict(data_missing_role)

    data_missing_content = {"role": "user", "order": 1}
    with pytest.raises(KeyError):
        Message.from_dict(data_missing_content)


def test_incorrect_types():
    """Test that Message class handles incorrect types as expected."""

    with pytest.raises(TypeError):
        Message(123, "Hello, world!", 1)  # role is not a string

    with pytest.raises(TypeError):
        Message("user", 123, 1)  # content is not a string

    with pytest.raises(TypeError):
        Message("user", "Hello, world!", "1")  # order is not an int
