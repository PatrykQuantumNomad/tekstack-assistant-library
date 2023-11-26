"""
This module provides utility functions for interacting with the OpenAI Assistant API. 
It includes functionalities for creating, managing, and utilizing assistants, threads, 
and files in an asynchronous manner.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""
import asyncio
from typing import List

from openai import AsyncOpenAI
from openai.pagination import AsyncCursorPage
from openai.types.beta.assistant import Assistant
from openai.types.beta.assistant_deleted import AssistantDeleted
from openai.types.beta.thread import Thread
from openai.types.beta.threads.run import Run
from openai.types.beta.threads.thread_message import ThreadMessage
from openai.types.file_deleted import FileDeleted
from openai.types.file_object import FileObject

from ..model.message import Message
from ..util.logger import AppLogger


class OpenAIAssistantService:
    """Provides services for interacting with the OpenAI Assistant API asynchronously.

    This class offers a range of static methods to create and manage OpenAI assistants,
    threads, messages, runs, and files using the AsyncOpenAI client.
    """

    @staticmethod
    def create_async_client(api_key: str, organization: str) -> AsyncOpenAI:
        """Creates an instance of AsyncOpenAI with the specified API key and organization.

        This method initializes an asynchronous client for interacting with the OpenAI API. It is
        designed to be used for creating a client instance that can be passed around and used
        within various parts of an application.

        Args:
            api_key (str): The API key to authenticate with the OpenAI API.
            organization (str): The organization under which the API key is registered.

        Returns:
            AsyncOpenAI: An instance of the AsyncOpenAI class initialized
                with the given credentials.
        """
        return AsyncOpenAI(api_key=api_key, organization=organization, max_retries=6)

    @staticmethod
    async def create_retrieval_assistant(
        client: AsyncOpenAI,
        name: str,
        instructions: str,
        description: str,
        model: str,
        file_ids: List[str],
    ) -> Assistant:
        """
        Asynchronously creates a retrieval assistant with the specified parameters.

        Args:
            client (AsyncOpenAI): The asynchronous client used to interact with the OpenAI API.
            name (str): The name of the assistant to be created.
            instructions (str): Instructions or guidelines for the assistant's operation.
            description (str): A brief description of the assistant's purpose or functionality.
            model (str): The model that the assistant will use for processing requests.
            file_ids (List[str]): A list of file IDs that the assistant will have access to.

        Returns:
            Assistant: An instance of the Assistant class, representing the newly created
                    retrieval assistant.

        Raises:
            OpenAIError: If the assistant creation fails due to API or network issues.
        """
        return await client.beta.assistants.create(
            name=name,
            description=description,
            instructions=instructions,
            tools=[{"type": "retrieval"}],
            model=model,
            file_ids=file_ids,
        )

    @staticmethod
    async def delete_assistant(client: AsyncOpenAI, assistant: Assistant) -> bool:
        """
        Asynchronously deletes an existing assistant.

        This method uses the provided AsyncOpenAI client to delete an assistant identified by
        its unique ID. It is primarily used to manage and clean up assistants that are no longer
        needed, thereby helping to maintain an organized and efficient assistant environment.

        Args:
            client (AsyncOpenAI): The asynchronous client used to interact with the OpenAI API.
            assistant (Assistant): The Assistant instance that needs to be deleted.

        Returns:
            bool: A flag indicating if the assistant was deleted or not.

        Raises:
            OpenAIError: If the assistant deletion fails due to API or network issues.
        """
        assistant_deleted: AssistantDeleted = await client.beta.assistants.delete(assistant.id)

        AppLogger.info(
            "Assistant %s was deleted: %s", assistant_deleted.id, assistant_deleted.deleted
        )

        return assistant_deleted.deleted

    @staticmethod
    async def create_thread(
        client: AsyncOpenAI,
    ) -> Thread:
        """
        Asynchronously creates a new conversation thread using the OpenAI API.

        Args:
            client (AsyncOpenAI): The asynchronous client used for interacting with the OpenAI API.

        Returns:
            Thread: An instance of the Thread class, representing the newly created conversation thread.

        Raises:
            OpenAIError: If there is an issue in thread creation due to API or network problems.
        """
        return await client.beta.threads.create()

    @staticmethod
    async def create_message_text(
        client: AsyncOpenAI, thread: Thread, message: str
    ) -> ThreadMessage:
        """
        Asynchronously sends a text message to a specified thread using the OpenAI API.

        Args:
            client (AsyncOpenAI): The asynchronous client used for interacting with the OpenAI API.
            thread (Thread): The conversation thread to which the message will be added.
            message (str): The text content of the message to be sent.

        Returns:
            ThreadMessage: An instance of the ThreadMessage class, representing the message
                        that was sent to the thread.

        Raises:
            OpenAIError: If there is an issue in sending the message due to API or network problems.
        """
        return await client.beta.threads.messages.create(
            thread_id=thread.id,
            role="user",
            content=message,
        )

    @staticmethod
    async def create_thread_run(
        client: AsyncOpenAI, assistant: Assistant, thread: Thread, instructions: str
    ) -> Run:
        """
        Asynchronously initiates a 'run' in a specified thread using a given assistant
        and set of instructions.

        Args:
            client (AsyncOpenAI): The asynchronous client used for interacting with the OpenAI API.
            assistant (Assistant): The assistant instance that will process the instructions.
            thread (Thread): The conversation thread where the interaction will take place.
            instructions (str): The specific instructions or query to be processed by the assistant.

        Returns:
            Run: An instance of the Run class, representing the initiated interaction within the thread.

        Raises:
            OpenAIError: If there is an issue in initiating the run due to API or network problems.
        """
        return await client.beta.threads.runs.create(
            thread_id=thread.id,
            assistant_id=assistant.id,
            instructions=instructions,
        )

    @staticmethod
    async def create_file(client: AsyncOpenAI, file_path: str) -> str:
        """
        Asynchronously uploads a file to the OpenAI API and returns its unique identifier.

        Args:
            client (AsyncOpenAI): The asynchronous client used for interacting with the OpenAI API.
            file_path (str): The path to the file that needs to be uploaded.

        Returns:
            str: The unique identifier of the uploaded file.

        Raises:
            OpenAIError: If there is an issue in uploading the file due to API or network problems.
            FileNotFoundError: If the specified file_path does not point to a valid file.
        """
        with open(file_path, "rb") as file_to_upload:
            file_object: FileObject = await client.files.create(
                file=file_to_upload, purpose="assistants"
            )

        AppLogger.info("File %s upload to OpenAI", file_path)
        return file_object.id

    @staticmethod
    async def delete_file(client: AsyncOpenAI, file_id: str) -> bool:
        """
        Asynchronously deletes a file from the OpenAI API using its unique identifier.

        Args:
            client (AsyncOpenAI): The asynchronous client used for interacting with the OpenAI API.
            file_id (str): The unique identifier of the file to be deleted.

        Returns:
            bool: A flag indicating that the file has been deleted or not.

        Raises:
            OpenAIError: If there is an issue in deleting the file due to API or network problems.
            ValueError: If the provided file_id is invalid or does not exist.
        """
        file_deleted: FileDeleted = await client.files.delete(file_id=file_id)

        AppLogger.info("File with id %s was %d.", file_deleted.id, file_deleted.deleted)

        return file_deleted.deleted

    @staticmethod
    async def response(client: AsyncOpenAI, thread: Thread, run: Run) -> List[Message]:
        """
        Asynchronously retrieves the response messages from a completed run within a thread.

        Args:
            client (AsyncOpenAI): The asynchronous client used for interacting with the OpenAI API.
            thread (Thread): The thread object representing a conversation or interaction thread.
            run (Run): The run object representing a specific execution within the thread.

        Returns:
            List[Message]: A list of `Message` objects representing the assistant's
                        responses in the interaction.

        Raises:
            OpenAIError: If there is an issue in retrieving the messages due to API
                or network problems.
        """
        run_status = await OpenAIAssistantService.get_run_status(client, thread.id, run.id, 20, 5)

        if run_status == "completed":
            return await OpenAIAssistantService.get_text_messages(client, thread.id)

        return []

    @staticmethod
    async def get_run_status(
        client: AsyncOpenAI, thread_id: str, run_id: str, max_attempts: int, delay: int
    ) -> str:
        """
        Asynchronously checks and retrieves the status of a specific run within a thread.

        This method repeatedly queries the OpenAI API to check the status of a run
        associated with a given thread until the run is completed or a maximum number of
        attempts is reached. It introduces a delay between each attempt to avoid excessive
        querying.

        Args:
            client (AsyncOpenAI): The asynchronous client instance used for interacting
                                with the OpenAI API.
            thread_id (str): The unique identifier of the thread for which the run status
                            is being checked.
            run_id (str): The unique identifier of the run whose status is being checked.
            max_attempts (int): The maximum number of attempts to check the run's status
                                before concluding the run is incomplete.
            delay (int): The number of seconds to wait between consecutive status checks.

        Returns:
            str: A string representing the status of the run. Returns 'completed' if the
                run is finished within the given attempts, and 'incomplete' otherwise.

        Raises:
            OpenAIError: If there is an issue retrieving the run's status due to API or
                        network problems.
            asyncio.TimeoutError: If an individual status check takes longer than expected,
                                indicating potential issues with the API or network.
        """
        for _ in range(max_attempts):
            run = await client.beta.threads.runs.retrieve(thread_id=thread_id, run_id=run_id)
            if run.status == "completed":
                return "completed"

            AppLogger.info(
                "Waiting for run to be completed. Thread: %s, Run: %s", thread_id, run_id
            )
            await asyncio.sleep(delay)
        return "incomplete"

    @staticmethod
    async def get_text_messages(client: AsyncOpenAI, thread_id: str) -> List[Message]:
        """
        Asynchronously retrieves last text messages sent by the assistant in a specified thread.

        Args:
            client (AsyncOpenAI): The asynchronous client used for interacting with the OpenAI API.
            thread_id (str): The unique identifier of the thread from which messages are
                to be retrieved.

        Returns:
            List[Message]: A list of `Message` objects, each representing a text message sent by
                        the assistant in the specified thread.

        Raises:
            OpenAIError: If there is an issue in retrieving messages due to API or network problems.
        """
        return_value: List[Message] = []

        async for thread_message in client.beta.threads.messages.list(
            thread_id=thread_id, order="desc"
        ):
            if thread_message.role == "assistant":
                contents = thread_message.content
                for content in contents:
                    if content.type == "text":
                        return_value.insert(0, Message(thread_message.role, content.text.value))
            else:  # stop after first assistant messages
                break

        return return_value

    @staticmethod
    async def retrieve_assistant(client: AsyncOpenAI, assistant_id: str) -> Assistant:
        """
        Asynchronously retrieves an assistant instance from the OpenAI API.

        Args:
            client (AsyncOpenAI): An instance of the AsyncOpenAI client.
            assistant_id (str): The unique identifier of the assistant to be retrieved.

        Returns:
            Assistant: An instance of the Assistant that was created from the assistant retrieved
                from OpenAI.

        Raises:
            OpenAIError: An error is raised if there is a problem in fetching the assistant,
            such as issues with network connectivity or problems with the OpenAI API service.
        """
        return await client.beta.assistants.retrieve(assistant_id=assistant_id)

    @staticmethod
    async def retrieve_thread(client: AsyncOpenAI, thread_id: str) -> Thread:
        """
        Asynchronously retrieves an assistant thread instance from the OpenAI API.

        Args:
            client (AsyncOpenAI): An instance of the AsyncOpenAI client.
            thread_id (str): The unique identifier of the assistant thread to be retrieved.

        Returns:
            Assistant: An instance of the Assistant that was created from the assistant retrieved
                from OpenAI.

        Raises:
            OpenAIError: An error is raised if there is a problem in fetching the assistant,
            such as issues with network connectivity or problems with the OpenAI API service.
        """
        return await client.beta.threads.retrieve(thread_id=thread_id)
