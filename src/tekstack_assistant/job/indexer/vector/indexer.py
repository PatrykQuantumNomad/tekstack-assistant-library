"""
This module provides the core functionality for indexing vectors. It defines abstract base classes
for vector databases as well as the main VectorIndexer class that coordinates
the indexing process.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""

import asyncio
import time
from abc import ABC, abstractmethod
from asyncio import Task
from typing import Any, List, Set

from ....exception.custom_exceptions import IndexingError
from ....model.index import Vector
from ....util.logger import AppLogger
from ..indexer_interface import BaseIndexer
from ..parser_interface import BaseFileParser


class BaseVectorDatabase(ABC):
    """Abstract base class for vector databases."""

    @abstractmethod
    async def setup(self) -> None:
        """
        Asynchronously set up the database before indexing.

        Raises:
            NotImplementedError: If the method is not implemented by a subclass.
        """
        raise NotImplementedError("Subclasses must implement this method.")

    @abstractmethod
    async def add_vectors(self, vectors: List[Vector]) -> None:
        """
        Asynchronously add a list of vectors to the database.

        Args:
            vectors (List[Vector]): The list of vectors to add.

        Raises:
            NotImplementedError: If the method is not implemented by a subclass.
        """
        raise NotImplementedError("Subclasses must implement this method.")


class IndexingStatus:
    """Tracks and logs the real-time status of the indexing process.

    Attributes:
        total_chunks_processed (int): Number of processed chunks.
        total_vectors_indexed (int): Number of vectors indexed successfully.
        errors_count (int): Number of errors encountered during indexing.
        last_error_message (str): Description of the last error encountered.
    """

    def __init__(self):
        self.total_chunks_processed: int = 0
        self.total_vectors_indexed: int = 0
        self.errors_count: int = 0
        self.last_error_message: str = ""
        self.start_time: float = 0.0

    def log_status(self) -> None:
        """Log the current indexing status."""

        duration = time.time() - self.start_time

        AppLogger.info(
            f"Total chunks processed: {self.total_chunks_processed}. "
            f"Total vectors indexed: {self.total_vectors_indexed}. "
            f"Errors encountered: {self.errors_count}. "
            f"Last error: {self.last_error_message}"
            f"Total duration: {duration:.2f} seconds."
        )


class VectorIndexer(BaseIndexer):
    """Handles the indexing of vectors from a JSONL file into a vector database.

    This class coordinates the parsing of vectors from a given file
    and their subsequent indexing into the provided database.

    Attributes:
        parser (BaseFileParser): Parser for extracting vectors from a file.
        database (BaseVectorDatabase): Database instance for vector indexing.
        max_active_tasks (int): Maximum number of tasks running concurrently.
        status (IndexingStatus): Current indexing status.
    """

    def __init__(
        self,
        parser: BaseFileParser,
        database: BaseVectorDatabase,
        max_active_tasks: int = 50,
        logging_interval: int = 10,
    ):
        """Initialize the vector indexer.

        Args:
            parser (FileParser[Vector]): The JSONL Vector parser instance.
            database (BaseVectorDatabase): The vector database instance.
            max_active_tasks (int, optional): Max number of tasks to run concurrently.
                Defaults to 50.
            logging_interval (int, optional): Time interval (in seconds) between
        """
        super().__init__()

        self.parser = parser
        self.database = database
        self.max_active_tasks = max_active_tasks
        self.status = IndexingStatus()
        self.logging_interval = logging_interval
        self.force_log = False

        AppLogger.info(
            (
                "Initializing vector indexer, with parser: %s, database: %s, "
                "max_active_tasks: %s, logging_interval: %s"
            ),
            self.parser,
            self.database,
            self.max_active_tasks,
            self.logging_interval,
        )

    async def _log_status_periodically(self, interval: int) -> None:
        """Logs the indexing status at regular intervals.

        Args:
            interval (int): Time interval (in seconds) between consecutive logs.
        """
        try:
            while True:
                if self.force_log:
                    self.status.log_status()
                    self.force_log = False  # Reset the flag
                else:
                    await asyncio.sleep(interval)
                    self.status.log_status()
        except asyncio.CancelledError:
            pass

    async def _index_chunk(self, chunk: List[Vector], chunk_number: int) -> None:
        """Indexes a chunk of vectors and updates the status.

        Args:
            chunk (List[Vector]): List of vectors to be indexed.
            chunk_number (int): The current chunk's sequence number.

        Raises:
            Exception: If an error occurs while indexing the chunk.
        """
        start_time = time.time()  # Start time for this chunk
        try:
            await self.database.add_vectors(chunk)
            self.status.total_vectors_indexed += len(chunk)
            self.status.total_chunks_processed += 1
            end_time = time.time()
            AppLogger.info(
                "Successfully indexed chunk %s in %.2f seconds.",
                chunk_number,
                end_time - start_time,
            )
        except Exception as exc:
            self.status.errors_count += 1
            self.status.last_error_message = str(exc)
            AppLogger.error("Failed to index chunk %s due to error: %s", chunk_number, str(exc))
            raise exc

    async def index(self) -> None:
        """Indexes vectors from the file into the vector database.

        Initiates the vector indexing process, manages tasks,
        handles exceptions, and logs status updates.

        Raises:
            IndexingError: If an error occurs during the indexing process.
        """

        self.status.start_time = time.time()

        # Start a periodic logger task to log status every few seconds.
        logger_task = asyncio.create_task(self._log_status_periodically(self.logging_interval))

        try:
            await self.database.setup()

            # Set to keep track of active tasks.
            active_tasks: Set[Task[Any]] = set()

            chunk_number = 0

            # Asynchronously iterate over chunks.
            async for chunk in self.parser.parse():
                chunk_number += 1
                task = asyncio.create_task(self._index_chunk(chunk, chunk_number))
                active_tasks.add(task)

                # Periodically gather completed tasks to ensure we don't accumulate too many.
                if len(active_tasks) >= self.max_active_tasks:
                    completed_tasks, _ = await asyncio.wait(
                        active_tasks, return_when=asyncio.FIRST_COMPLETED
                    )
                    # Handle exceptions in completed tasks and remove
                    # them from the active_tasks set.
                    for task in completed_tasks:
                        if exc := task.exception():
                            self.status.errors_count += 1
                            self.status.last_error_message = str(exc)
                            AppLogger.exception("Task failed with exception: %s", str(exc))
                            raise IndexingError(
                                description=f"Failed in an indexing task: {str(exc)}"
                            ) from exc
                    active_tasks -= completed_tasks

            # Wait for any remaining tasks to complete.
            results = await asyncio.gather(*active_tasks, return_exceptions=True)
            errors_count = 0
            for result in results:
                if isinstance(result, Exception):
                    errors_count += 1
                    AppLogger.exception("Task failed with exception: %s", str(result))

            AppLogger.info("Indexing completed. Task Errors: %s", errors_count)
            self.force_log = True
            logger_task.cancel()
            await logger_task
            self.status.log_status()
        except Exception as exc:
            self.force_log = True
            logger_task.cancel()
            
            try:
                await logger_task
            except asyncio.CancelledError:
                pass  # The logger task was expected to be cancelled here.

            self.status.log_status()
            AppLogger.exception("Failed to index vectors due to error: %s", str(exc))
            raise IndexingError(description=f"Failed to index vectors: {str(exc)}") from exc
