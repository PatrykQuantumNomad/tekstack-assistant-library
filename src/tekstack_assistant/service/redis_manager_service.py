"""
Module responsible for handling interactions with Redis.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""
from datetime import timedelta
from typing import Any, Dict, cast

from slack_bolt.request.internals import extract_actor_team_id, extract_channel_id

from ..dao.redis_dao_json_async import AsyncJSONRedisDAO
from ..exception.custom_exceptions import SlackServiceError
from ..model.conversation import Conversation, ConversationConfig
from ..model.message import Message
from ..util.logger import AppLogger


class RedisManagerService:
    """
    Service class responsible for managing Redis operations related to conversations.

    This class provides utility methods to update, process, and manage conversations
    stored in Redis. It interacts with the Redis Data Access Object to perform CRUD operations.
    """

    # Expiration time of the conversation Redis JSON.
    CONVERSATION_EXPIRY: timedelta = timedelta(days=3)

    @staticmethod
    async def remove_last_message_from_conversation(
        redis_dao: AsyncJSONRedisDAO, conversation: Conversation
    ) -> None:
        """Remove the last message from a conversation.

        Args:
            redis_dao (AsyncJSONRedisDAO): The Redis Data Access Object used for database interaction.
            conversation (Conversation): The conversation to remove the last message from.

        Returns:
            None
        """
        conversation.remove_last_message()
        if await redis_dao.client.exists(conversation.thread_id) == 1:
            await redis_dao.set_json(conversation.thread_id, conversation.to_json())

    @staticmethod
    async def update_conversation(
        redis_dao: AsyncJSONRedisDAO, conversation: Conversation, message: Message
    ) -> None:
        """Update a conversation with a new message.

        Args:
            redis_dao (AsyncJSONRedisDAO): The Redis Data Access Object used for database interaction.
            conversation (Conversation): The conversation to update.
            message (Message): The message to add to the conversation.

        Returns:
            None
        """
        # Add the new message to the conversation
        conversation.add_message(message.role, message.content)

        # Save the conversation to Redis
        if await redis_dao.client.exists(conversation.thread_id) == 1:
            await redis_dao.set_json(conversation.thread_id, conversation.to_json())

    @staticmethod
    async def process_conversation(
        redis_dao: AsyncJSONRedisDAO, event_body: Dict[str, Any], prompt: str, system_prompt: str
    ) -> Conversation:
        """
        Process a Slack conversation based on an input payload and prompt.

        If a conversation exists in Redis, it is retrieved and updated with a user message.
        If not, a new conversation is created, a system message is added,
        and it is then stored in Redis.

        Args:
            redis_dao (AsyncJSONRedisDAO): The Redis Data Access Object used for database interaction.
            event_body (Dict[str, Any]): The event payload from Slack.
            prompt (str): The user prompt.
            system_prompt (str): The system prompt.

        Returns:
            conversation (Conversation): The updated or newly created conversation.
        """
        # Get Slack thread ID from the payload, which is used to identify the conversation.
        event = event_body["event"]
        thread_id = event.get("thread_ts", None) or event["ts"]
        if thread_id is None:
            raise SlackServiceError(description="Thread ID is missing from event payload.")

        team_id = extract_actor_team_id(event_body)
        if team_id is None:
            raise SlackServiceError(description="Team ID is missing from event payload.")

        channel_id = extract_channel_id(event_body)
        if channel_id is None:
            raise SlackServiceError(description="Channel ID is missing from event payload.")

        AppLogger.debug("Processing conversation: %s, %s, %s.", thread_id, team_id, channel_id)

        # Check if conversation exists in Redis
        if await redis_dao.client.exists(thread_id) == 1:
            # Retrieve existing conversation
            json_conv = cast(Dict[str, Any], await redis_dao.get_json(thread_id))
            AppLogger.debug(f"Retrieved conversation from Redis: {json_conv}")
            conversation = Conversation.from_json(json_conv)
        else:
            # Create a new conversation object
            conversation = Conversation(
                config=ConversationConfig(
                    thread_id=thread_id,
                    team=team_id,
                    channel=channel_id,
                )
            )

            # Add system message to the conversation
            conversation.add_system_message(system_prompt)

        # Add user message to the conversation
        conversation.add_user_message(prompt)

        # Save conversation to Redis
        await redis_dao.set_and_expire_json(
            thread_id, conversation.to_json(), RedisManagerService.CONVERSATION_EXPIRY
        )

        AppLogger.debug("Saved conversation to Redis: %s", conversation)

        return conversation
