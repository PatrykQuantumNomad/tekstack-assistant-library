"""
Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""
from typing import Any

from ..dao.redis_dao_json import JSONRedisDAO
from ..flask.utils.flask_logger_config import FlaskLoggerConfig
from ..model.conversation import Conversation
from .redis_manager_service import RedisManagerService


class MessageProcessorService:
    """
    Service class responsible for processing Slack messages and generating Slack blocks.

    This class provides utility methods to process Slack messages, generate Slack blocks for
    state change interactions, execute commands, and handle other Slack-related tasks.

    Attributes:
        BUTTON_APPROVE_ID (str): Identifier for the "Approve" button in Slack blocks.
        BUTTON_REJECT_ID (str): Identifier for the "Reject" button in Slack blocks.
    """

    BUTTON_APPROVE_ID: str = "button-action-approve-state-change"
    BUTTON_REJECT_ID: str = "button-action-reject-state-change"

    @staticmethod
    def create_state_change_blocks(
        content: str, remove_actions: bool = False
    ) -> list[dict[str, Any]]:
        """
        Create Slack blocks for state change interactions.

        This method generates a list of Slack block structures used for interactions.
        It consists of a section block that displays the provided content and, optionally,
        an actions block with buttons for applying or rejecting state changes.

        Args:
            content (str): The main text content to display in the section block.
            remove_actions (bool, optional): If set to True, the actions block with buttons
                will not be appended. Defaults to False.

        Returns:
            list[dict[str, Any]]: A list of Slack block structures.
        """
        # Create the initial section block with the provided content
        blocks: list[dict[str, Any]] = [
            {"type": "section", "text": {"type": "mrkdwn", "text": f"{content}"}}
        ]

        # If the actions shouldn't be removed, append an actions block with "Apply"
        # and "Reject" buttons
        if not remove_actions:
            blocks.append(
                {
                    "type": "actions",
                    "elements": [
                        {
                            "type": "button",
                            "text": {"type": "plain_text", "text": "Apply"},
                            "value": "click_approve_state_change",
                            "action_id": MessageProcessorService.BUTTON_APPROVE_ID,
                            "style": "danger",
                        },
                        {
                            "type": "button",
                            "text": {"type": "plain_text", "text": "Reject"},
                            "value": "click_reject_state_change",
                            "action_id": MessageProcessorService.BUTTON_REJECT_ID,
                            "style": "primary",
                        },
                    ],
                },
            )

        return blocks

    @staticmethod
    def split_text_into_blocks(text: str, max_chars: int) -> list[str]:
        """Split the text into chunks no larger than max_chars

        Args:
            text (str): The string to split.
            max_chars (int): The maximum number of characters in each block.

        Returns:
            list[str]: A list of strings split based on the max_chars.
        """
        return [text[i : i + max_chars] for i in range(0, len(text), max_chars)]

    @staticmethod
    def invalid_block(
        redis_dao: JSONRedisDAO, conversation: Conversation, response: str
    ) -> list[dict[str, Any]]:
        """
        Handle invalid SQL commands and generate a Slack response block.

        This method logs a warning for an invalid SQL command, creates a Slack block with the
        provided response message, and removes the last message from the conversation since
        only valid commands are tracked.

        Args:
            redis_dao (JSONRedisDAO): The Data Access Object for Redis operations.
            conversation (Conversation): The current conversation context.
            response (str): The response message to be displayed in the Slack block.

        Returns:
            list[dict[str, Any]]: A list of Slack block structures for the response.

        """
        FlaskLoggerConfig.warn("Received invalid SQL command. Skipping execution.")

        # Compose the Slack blocks for the response
        blocks = [
            {
                "type": "section",
                "text": {"type": "mrkdwn", "text": response},
            },
        ]

        # Remove the last message from the conversation. We only track valid commands.
        RedisManagerService.remove_last_message_from_conversation(redis_dao, conversation)

        return blocks
