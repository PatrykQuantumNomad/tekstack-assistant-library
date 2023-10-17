"""
Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.

This module defines a class for representing a message
in a conversation.
"""

from typing import Any


class Message:
    """A class used to represent a message in a conversation.

    Attributes
    ----------
    role : str
        The role of the entity sending the message (e.g. 'system', 'user', 'assistant').
    content : str
        The content of the message.
    order : int
        To support the ordering of messages in a conversation.

    Methods
    -------
    to_dict() -> Dict[str, str]:
        Returns the attributes of the Message instance as a dictionary.
    """

    def __init__(self, role: str, content: str, order: int = 1):
        """
        Constructs all the necessary attributes for the message object.

        Parameters
        ----------
            role : str
                The role of the entity sending the message (e.g. 'system', 'user', 'assistant').
            content : str
                The content of the message.
            order : int
                To support the ordering of messages in a conversation.
        """

        if not isinstance(role, str):
            raise TypeError(f"'role' must be str, not {type(role).__name__}")
        if not isinstance(content, str):
            raise TypeError(f"'content' must be str, not {type(content).__name__}")
        if not isinstance(order, int):
            raise TypeError(f"'order' must be int, not {type(order).__name__}")

        self.role = role
        self.content = content
        self.order = order

    def to_dict(self, include_order: bool = True) -> dict[str, Any]:
        """
        Returns the attributes of the Message instance as a dictionary.

        Parameters
        ----------
        include_order : bool, default=True
            If True, includes 'order' in the returned dictionary. Otherwise, 'order' is omitted.

        Returns
        -------
        dict
            A dictionary mapping 'role','content', and 'order' to their corresponding values.
        """
        result: dict[str, Any] = {"role": self.role, "content": self.content}

        if include_order:
            result["order"] = self.order

        return result

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Message":
        """Construct a Message instance from a dictionary.

        This class method is used for creating a new Message instance
        from a dictionary of attributes. It is particularly useful for
        converting data retrieved from Redis (stored in JSON format)
        back into a Message object.

        Parameters
        ----------
        data : dict[str, Any]
            A dictionary representing a Message. It must contain 'role'
            and 'content' keys.

        Returns
        -------
        Message
            A new Message instance with the role and content from the input data.
        """
        return cls(data["role"], data["content"], data["order"])

    def __str__(self) -> str:
        """Return a string representation of the Message instance.

        Returns:
            str: A string representation of the Message instance.
        """
        return f"Message(role={self.role}, content={self.content}, order={self.order})"
