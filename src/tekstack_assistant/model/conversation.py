"""
Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.

This module defines a class for capturing a conversation,
including the history of the conversation.
"""
from dataclasses import asdict, dataclass, fields
from typing import Any, Optional

from termcolor import colored

from .message import Message


@dataclass
class ConversationConfig:
    """A configuration object for a Conversation.

    Attributes:
    ----------
    app_id : str
        ID of the Slack application. Default is an empty string.
    team : str
        Slack team or workspace. Default is an empty string.
    channel : str
        Channel in Slack where the conversation is happening. Default is an empty string.
    thread_id : str
        ID of the thread in Slack where the conversation is happening. Default is an empty string.
    """

    app_id: str
    team: str
    channel: str
    thread_id: str

    def __post_init__(self):
        """Validate that all fields are provided after initialization."""
        for field in fields(self):
            if getattr(self, field.name) == "":
                raise ValueError(f"{field.name} must be provided.")

    def __eq__(self, other: Any) -> bool:
        """Override the default Equals behavior.

        Args:
        ----
        other : Any
            Other object to compare for equality.

        Returns:
        -------
        bool
            True if the other object is of type ConversationConfig and its thread_id
            matches with the current object's thread_id. False otherwise.
        """
        if isinstance(other, ConversationConfig):
            return self.thread_id == other.thread_id
        return NotImplemented

    def __hash__(self) -> int:
        """Override the default hash behavior.

        Returns:
        -------
        int
            Hash value based on the thread_id.
        """
        return hash(self.thread_id)

    def __str__(self) -> str:
        """Override the default str behavior.

        Returns:
        -------
        str
            String representation of the ConversationConfig.
        """
        return str(asdict(self))


class Conversation:
    """A class that represents a conversation with a history of messages."""

    USER_ROLE = "user"
    SYSTEM_ROLE = "system"
    ASSISTANT_ROLE = "assistant"

    # List of roles that can be used as message roles.
    ROLES = [SYSTEM_ROLE, USER_ROLE, ASSISTANT_ROLE, "function"]

    def __init__(
        self,
        config: Optional[ConversationConfig] = None,
        history: Optional[list[Message]] = None,
        was_loaded: Optional[bool] = False,
    ) -> None:
        """Construct a new Conversation instance."""

        self.config = config
        self.history = history or []
        self.role_to_color: dict[str, str] = {
            "system": "red",
            "user": "green",
            "assistant": "blue",
            "function": "magenta",
        }
        # A flag that indicates whether the conversation was loaded from JSON.
        self.was_loaded = was_loaded

    @property
    def thread_id(self) -> str:
        """Get the thread ID of the conversation.

        Raises:
            ValueError: If the thread ID is not provided.

        Returns:
            str: The thread ID of the conversation
        """
        if self.config is not None:
            return self.config.thread_id

        raise ValueError("Conversation configuration not provided.")

    def add_message(self, role: str, content: str) -> None:
        """
        Add a Message to the conversation history.

        Args
        ----
        role: str
            Role of the message sender (e.g. "system", "user", "assistant").
        content: str
            Content of the message.
        """

        if role not in self.ROLES:
            raise ValueError(f"Invalid role '{role}', allowed roles are {self.ROLES}")

        if len(self.history) > 0:
            last_message: Message = self.history[-1]
            order = last_message.order + 1
        else:
            order = 1

        message = Message(role, content, order)
        self.history.append(message)

    def add_messages(self, messages: list[Message]) -> None:
        """Add a list of Messages to the conversation history.

        Args
        ----
        messages: list[Message]
            List of Messages to add to the conversation history.
        """
        self.history.extend(messages)

    def add_user_message(self, content: str) -> None:
        """
        Add a user message to the conversation history.
        With role of user.

        Args
        ----
        content: str
            Content of the message.
        """

        assert self.USER_ROLE in self.ROLES, f"Role '{self.USER_ROLE}' is not found in {self.ROLES}"
        self.add_message(role=self.USER_ROLE, content=content)

    def add_system_message(self, content: str) -> None:
        """
        Add a system message to the conversation history.
        With role of system.

        Args
        ----
        content: str
            Content of the message.
        """

        assert (
            self.SYSTEM_ROLE in self.ROLES
        ), f"Role '{self.SYSTEM_ROLE}' is not found in {self.ROLES}"
        self.add_message(role=self.SYSTEM_ROLE, content=content)

    def add_assistant_message(self, content: str) -> None:
        """
        Add a assistant message to the conversation history.
        With role of system.

        Args
        ----
        content: str
            Content of the message.
        """

        assert (
            self.ASSISTANT_ROLE in self.ROLES
        ), f"Role '{self.ASSISTANT_ROLE}' is not found in {self.ROLES}"
        self.add_message(role=self.ASSISTANT_ROLE, content=content)

    def display_to_console(self) -> None:
        """
        Print the conversation history to the console.

        Message roles are color-coded for better differentiation.
        """
        for message in self.history:
            print(
                colored(
                    f"{message.role}: {message.content}\n\n",
                    self.role_to_color[message.role],
                )
            )

    def display_to_html(self) -> str:
        """
        Return the conversation history as colored HTML.

        Returns
        -------
        str
            The conversation history formatted as a string of HTML.
        """
        html_output: str = ""
        for message in self.history:
            colored_text = (
                f"<text style='color:{self.role_to_color[message.role]}'>"
                f"{message.role}: {message.content}</text><br>"
            )
            html_output += colored_text
        return html_output

    def to_dict_for_open_ai(self) -> list[dict[str, Any]]:
        """Convert the Conversation instance to a list of message dictionary.

        Returns
        -------
        list[dict[str, Any]]
            A list of dictionary representing a message.
        """
        messages: list[dict[str, Any]] = []

        # Convert the history to a list of dictionaries
        for message in self.history:
            messages.append(message.to_dict(include_order=False))

        return messages

    def to_json(self) -> dict[str, Any]:
        """Convert the Conversation instance to a JSON string.

        This method is useful for storing the instance in a database or sending it over a network.

        Returns
        -------
        dict[str, Any]: The JSON representation of the instance.
        """
        if self.config is None:
            raise ValueError("Config is required.")
        if len(self.history) == 0:
            raise ValueError("History is required.")

        return {
            "app_id": self.config.app_id,
            "team": self.config.team,
            "channel": self.config.channel,
            "thread_id": self.config.thread_id,
            "history": [message.to_dict() for message in self.history],
        }

    @classmethod
    def from_json(cls, data: dict[str, Any]) -> "Conversation":
        """Create a Conversation instance from a JSON string.

        This method is useful for loading the instance from a database or receiving
        it from a network.

        Args:
            data (dict[str, Any]) The JSON representation of a Conversation instance.

        Returns
            Conversation: The new Conversation instance.
        """
        history: list[Message] = [Message.from_dict(message) for message in data["history"]]
        history.sort(key=lambda message: message.order)
        return cls(
            config=ConversationConfig(
                data["app_id"], data["team"], data["channel"], data["thread_id"]
            ),
            history=history,
            was_loaded=True,
        )

    def remove_last_message(self) -> None:
        """
        Remove the last message from the conversation history.

        The method operates by invoking the 'pop' method on the history list.
        Before popping an item, it checks if the list is not empty. No return value is expected.
        """
        if self.history and len(self.history) > 0:
            self.history.pop()

    def __str__(self) -> str:
        """Override the default str behavior.

        Returns:
        -------
        str
            String representation of the Conversation.
        """
        config_str = str(self.config) if self.config else ""
        history_str = [str(message) for message in self.history]
        return f"Conversation(config={config_str}, history={history_str})"
