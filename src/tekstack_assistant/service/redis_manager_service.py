"""
Module responsible for handling interactions with Redis.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""
from datetime import timedelta

from ..dao.redis_dao_json import JSONRedisDAO
from ..exception.custom_exceptions import SlackServiceError
from ..model.conversation import Conversation, ConversationConfig
from ..model.message import Message
from ..model.slack.events import EventPayload


class RedisManagerService:
    """
    Service class responsible for managing Redis operations related to conversations.

    This class provides utility methods to update, process, and manage conversations
    stored in Redis. It interacts with the Redis Data Access Object to perform CRUD operations.
    """

    # Expiration time of the conversation Redis JSON.
    CONVERSATION_EXPIRY: timedelta = timedelta(days=3)

    @staticmethod
    def remove_last_message_from_conversation(
        redis_dao: JSONRedisDAO, conversation: Conversation
    ) -> None:
        """Remove the last message from a conversation.

        Args:
            redis_dao (JSONRedisDAO): The Redis Data Access Object used for database interaction.
            conversation (Conversation): The conversation to remove the last message from.

        Returns:
            None
        """
        conversation.remove_last_message()
        if redis_dao.client.exists(conversation.thread_id) == 1:
            redis_dao.set_json(conversation.thread_id, conversation.to_json())

    @staticmethod
    def update_conversation(
        redis_dao: JSONRedisDAO, conversation: Conversation, message: Message
    ) -> None:
        """Update a conversation with a new message.

        Args:
            redis_dao (JSONRedisDAO): The Redis Data Access Object used for database interaction.
            conversation (Conversation): The conversation to update.
            message (Message): The message to add to the conversation.

        Returns:
            None
        """
        # Add the new message to the conversation
        conversation.add_message(message.role, message.content)

        # Save the conversation to Redis
        if redis_dao.client.exists(conversation.thread_id) == 1:
            redis_dao.set_json(conversation.thread_id, conversation.to_json())

    @staticmethod
    def process_conversation(
        redis_dao: JSONRedisDAO, event_payload: EventPayload, prompt: str, system_prompt: str
    ) -> Conversation:
        """
        Process a Slack conversation based on an input payload and prompt.

        If a conversation exists in Redis, it is retrieved and updated with a user message.
        If not, a new conversation is created, a system message is added,
        and it is then stored in Redis.

        Args:
            redis_dao (JSONRedisDAO): The Redis Data Access Object used for database interaction.
            event_payload (EventPayload): The Slack payload, which contains event and app info.
            prompt (str): The user prompt.
            system_prompt (str): The system prompt.

        Returns:
            conversation (Conversation): The updated or newly created conversation.
        """
        # Get Slack thread ID from the payload, which is used to identify the conversation.
        thread_id = event_payload.event.ts

        if thread_id is None:
            raise SlackServiceError(description="Thread ID is missing from event payload.")

        # Check if conversation exists in Redis
        if redis_dao.client.exists(thread_id) == 1:
            # Retrieve existing conversation
            conversation = Conversation.from_json(redis_dao.get_json(thread_id))
        else:
            # Create a new conversation object
            conversation = Conversation(
                config=ConversationConfig(
                    app_id=event_payload.api_app_id,
                    thread_id=thread_id,
                    team=event_payload.team_id,
                    channel=event_payload.event.channel,
                )
            )

            # Add system message to the conversation
            conversation.add_system_message(system_prompt)

        # Add user message to the conversation
        conversation.add_user_message(prompt)

        # Save conversation to Redis
        redis_dao.set_and_expire_json(
            thread_id, conversation.to_json(), RedisManagerService.CONVERSATION_EXPIRY
        )

        return conversation
