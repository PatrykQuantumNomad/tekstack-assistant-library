"""
Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.

Description: Unit test for the conversation class.
"""

import io
import sys

import pytest
from pytest import fixture

from src.tekstack_assistant.model.conversation import Conversation, ConversationConfig
from src.tekstack_assistant.model.message import Message


@fixture
def configuration_config() -> ConversationConfig:
    """Creates a new ConfigurationConfig to used with tests."""
    return ConversationConfig("app1", "team1", "channel1", "thread1")


@fixture
def test_conversation(configuration_config: ConversationConfig) -> Conversation:
    """Creates a new class to used with tests."""
    return Conversation(config=configuration_config)


def test_conversation_config_initialization():
    """Test that a configuration can be initialized."""

    config = ConversationConfig(
        app_id="app_id", team="team", channel="channel", thread_id="thread_id"
    )

    assert config.app_id == "app_id"
    assert config.team == "team"
    assert config.channel == "channel"
    assert config.thread_id == "thread_id"


def test_conversation_config_initialization_failure():
    """Test failed initialization due to missing fields"""

    with pytest.raises(ValueError) as e:
        ConversationConfig(app_id="", team="team", channel="channel", thread_id="thread_id")

    assert str(e.value) == "app_id must be provided."


def test_conversation_config_equality():
    """Test the __eq__ method"""

    config1 = ConversationConfig(
        app_id="app_id", team="team", channel="channel", thread_id="thread_id1"
    )

    config2 = ConversationConfig(
        app_id="app_id", team="team", channel="channel", thread_id="thread_id2"
    )

    assert config1 != config2

    config3 = ConversationConfig(
        app_id="app_id", team="team", channel="channel", thread_id="thread_id1"
    )

    assert config1 == config3


def test_conversation_config_hash():
    """Test the __hash__ method"""

    config = ConversationConfig(
        app_id="app_id", team="team", channel="channel", thread_id="thread_id"
    )

    assert hash(config) == hash("thread_id")


def test_conversation_config_equality(configuration_config: ConversationConfig):
    """Test the __eq__ method for ConversationConfig."""

    # Create a second config with the same parameters
    same_config = ConversationConfig("app1", "team1", "channel1", "thread1")

    # They should be equal
    assert configuration_config == same_config

    # Create a third config with different parameters
    different_config = ConversationConfig("app2", "team2", "channel2", "thread2")

    # They should not be equal
    assert configuration_config != different_config


def test_conversation_config_str(configuration_config: ConversationConfig):
    """Test the __str__ method for ConversationConfig."""

    expected_str = (
        "{'app_id': 'app1', 'team': 'team1', 'channel': 'channel1', 'thread_id': 'thread1'}"
    )

    assert str(configuration_config) == expected_str


def test_conversation_config_equality_different_type(configuration_config: ConversationConfig):
    """Test the __eq__ method when comparing with a different type."""

    # Create an object of a different type
    different_type = "This is a string, not a ConversationConfig"

    # Comparison should return NotImplemented
    assert configuration_config.__eq__(different_type) is NotImplemented


def test_add_message(test_conversation: Conversation):
    """Test that a message can be added."""

    test_conversation.add_message("user", "Hello, world!")
    assert len(test_conversation.history) == 1
    assert test_conversation.history[0].role == "user"
    assert test_conversation.history[0].content == "Hello, world!"


def test_display(test_conversation: Conversation):
    """Test that display does not raise errors."""

    test_conversation.add_message("system", "Starting system...")
    try:
        test_conversation.display_to_console()
    except Exception as exc:
        pytest.fail(f"Display raised an exception: {exc}")


def test_display_multiple_messages(test_conversation: Conversation):
    """Test that display correctly outputs multiple messages."""

    test_conversation.add_message("user", "Hello, world!")
    test_conversation.add_message("system", "System started.")
    test_conversation.add_message("assistant", "How can I assist you today?")

    # Redirect stdout to a buffer
    old_stdout = sys.stdout
    sys.stdout = io.StringIO()

    test_conversation.display_to_console()

    # Get output and reset stdout to normal
    output = sys.stdout.getvalue()
    sys.stdout = old_stdout

    expected_output = (
        "user: Hello, world!\n\n\n"
        "system: System started.\n\n\n"
        "assistant: How can I assist you today?\n\n\n"
    )

    assert output == expected_output


def test_display_to_html(test_conversation: Conversation):
    """Test that display_to_html correctly outputs HTML for multiple messages."""

    test_conversation.add_message("user", "Hello, world!")
    test_conversation.add_message("system", "System started.")
    test_conversation.add_message("assistant", "How can I assist you today?")

    output = test_conversation.display_to_html()

    expected_output = (
        "<text style='color:green'>user: Hello, world!</text><br>"
        "<text style='color:red'>system: System started.</text><br>"
        "<text style='color:blue'>assistant: How can I assist you today?</text><br>"
    )

    assert output == expected_output


def test_empty_conversation_display(test_conversation: Conversation):
    """Test that an empty conversation displays correctly."""

    old_stdout = sys.stdout
    sys.stdout = io.StringIO()

    test_conversation.display_to_console()

    output = sys.stdout.getvalue()
    sys.stdout = old_stdout

    assert output == ""  # should be empty for empty conversation


def test_conversation_to_from_json(test_conversation: Conversation):
    """Test that a conversation can be converted to JSON and back."""

    test_conversation.add_user_message("testing")

    # Convert the conversation to JSON
    json_dict = test_conversation.to_json()

    # Load a new conversation from the JSON
    new_conversation = Conversation.from_json(json_dict)

    # The new conversation should have the same attributes as the original
    assert new_conversation.config == test_conversation.config
    config: ConversationConfig = test_conversation.config
    new_config: ConversationConfig = new_conversation.config

    assert config.app_id == new_config.app_id
    assert config.team == new_config.team
    assert config.channel == new_config.channel
    assert config.thread_id == new_config.thread_id

    # The new conversation should have the same messages as the original
    for message, new_message in zip(test_conversation.history, new_conversation.history):
        assert message.role == new_message.role
        assert message.content == new_message.content


def test_to_dict_for_open_ai(test_conversation: Conversation) -> None:
    """Test that a conversation can be converted to JSON and back."""

    # Given
    # Create some messages
    messages: list[Message] = [
        Message("system", "You are a helpful assistant."),
        Message("user", "Knock knock."),
        Message("assistant", "Who's there?"),
        Message("user", "Orange."),
    ]

    test_conversation.add_messages(messages)

    # When
    result = test_conversation.to_dict_for_open_ai()

    # Then
    except_result = [message.to_dict(include_order=False) for message in messages]
    assert result == except_result


def test_invalid_message_addition(test_conversation: Conversation):
    """Test that adding an invalid message type raises an exception."""
    with pytest.raises(ValueError):
        test_conversation.add_message(12345, "This is an invalid message.")


def test_invalid_role(test_conversation: Conversation):
    """Test that adding an invalid role raises an exception."""
    with pytest.raises(ValueError):
        test_conversation.add_message("invalid_role", "Hello, world!")


def test_empty_message(test_conversation: Conversation):
    """Test that the system can handle an empty message."""
    test_conversation.add_message("user", "")
    assert test_conversation.history[0].content == ""


def test_conversation_thread_id(test_conversation: Conversation):
    """Test the thread_id property of the Conversation class."""

    # Check the initial thread_id
    assert test_conversation.thread_id == "thread1"

    # Change the thread_id of the config
    test_conversation.config.thread_id = "new_thread_id"

    # Verify that the thread_id of the conversation has been updated
    assert test_conversation.thread_id == "new_thread_id"


def test_conversation_thread_id_empty_string(test_conversation: Conversation):
    """Test that a ValueError is raised when the thread_id of the Conversation
    config is set to an empty string."""

    test_conversation.config = None

    with pytest.raises(ValueError) as exc_info:
        test_conversation.thread_id

    assert str(exc_info.value) == "Conversation configuration not provided."


def test_add_system_message(test_conversation: Conversation):
    """Test that a system message can be added."""

    test_conversation.add_system_message("System check completed.")
    assert len(test_conversation.history) == 1
    assert test_conversation.history[0].role == "system"
    assert test_conversation.history[0].content == "System check completed."


def test_add_assistant_message(test_conversation: Conversation):
    """Test that an assistant message can be added."""

    test_conversation.add_assistant_message("How may I assist you?")
    assert len(test_conversation.history) == 1
    assert test_conversation.history[0].role == "assistant"
    assert test_conversation.history[0].content == "How may I assist you?"


def test_add_system_and_assistant_messages(test_conversation: Conversation):
    """Test that both system and assistant messages can be added."""

    test_conversation.add_system_message("System check completed.")
    test_conversation.add_assistant_message("How may I assist you?")
    assert len(test_conversation.history) == 2
    assert test_conversation.history[0].role == "system"
    assert test_conversation.history[0].content == "System check completed."
    assert test_conversation.history[1].role == "assistant"
    assert test_conversation.history[1].content == "How may I assist you?"


def test_to_json_no_history(test_conversation: Conversation):
    """Test that to_json raises an error if there are no messages in the history."""

    with pytest.raises(ValueError) as exc:
        test_conversation.to_json()

    assert str(exc.value) == "History is required."


def test_to_json_no_config(test_conversation: Conversation):
    """Test that to_json raises an error if there are no messages in the history."""

    test_conversation.config = None
    with pytest.raises(ValueError) as exc:
        test_conversation.to_json()

    assert str(exc.value) == "Config is required."


def test_remove_last_message(test_conversation: Conversation):
    """Test that remove_last_message correctly removes the most recent message."""

    test_conversation.add_system_message("System check completed.")
    test_conversation.add_user_message("Hello!")
    assert len(test_conversation.history) == 2

    test_conversation.remove_last_message()
    assert len(test_conversation.history) == 1
    last_message = test_conversation.history[-1]
    assert last_message.role == "system"
    assert last_message.content == "System check completed."


def test_conversation_str(test_conversation: Conversation):
    """Test that __str__ correctly outputs the conversation history."""

    test_conversation.add_user_message("Hello!")
    test_conversation.add_system_message("System check completed.")

    expected_output = (
        "Conversation(config={'app_id': 'app1', 'team': 'team1', 'channel': "
        "'channel1', 'thread_id': 'thread1'}, history=['Message(role=user, "
        "content=Hello!, order=1)', 'Message(role=system, "
        "content=System check completed., order=2)'])"
    )
    assert str(test_conversation) == expected_output
