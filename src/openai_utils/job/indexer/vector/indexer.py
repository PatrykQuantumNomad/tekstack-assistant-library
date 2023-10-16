"""
This module provides the core functionality for indexing vectors. It defines abstract base classes
for vector databases as well as the main VectorIndexer class that coordinates
the indexing process.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""

import asyncio
from abc import ABC, abstractmethod
from asyncio import Task
from typing import Any, List, Set, cast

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


class VectorIndexer(BaseIndexer):
    """Handles the indexing of vectors from a JSONL file into a vector database.

    This class coordinates the process of parsing vectors from the provided file and
    subsequently indexing these vectors into the given database.

    Attributes:
        parser (BaseFileParser): The parser responsible for extracting vectors from a file.
        database (BaseVectorDatabase): The database instance for indexing vectors.
        max_active_tasks (int): Max number of tasks to run concurrently.
    """

    def __init__(
        self, parser: BaseFileParser, database: BaseVectorDatabase, max_active_tasks: int = 50
    ):
        """Initialize the vector indexer.

        Args:
            parser (FileParser[Vector]): The JSONL Vector parser instance.
            database (BaseVectorDatabase): The vector database instance.
            max_active_tasks (int, optional): Max number of tasks to run concurrently.
                Defaults to 50.
        """
        super().__init__()

        self.parser = parser
        self.database = database
        self.max_active_tasks = max_active_tasks

        AppLogger.info(
            "Initializing vector indexer, with parser: %s, database: %s, max_active_tasks: %s",
            self.parser,
            self.database,
            self.max_active_tasks,
        )

    async def index(self) -> None:
        """Indexes vectors from the file into the vector database.

        Raises:
            IndexingError: If an error occurs during the indexing process.
        """

        try:
            await self.database.setup()

            # Set to keep track of active tasks.
            active_tasks: Set[Task[Any]] = set()

            # Asynchronously iterate over chunks.
            async for chunk in self.parser.parse():
                # Create an indexing task for the current chunk and start it immediately.
                task = asyncio.create_task(self.database.add_vectors(cast(List[Vector], chunk)))
                active_tasks.add(task)

                # Periodically gather completed tasks to ensure we don't accumulate too many.
                if len(active_tasks) >= self.max_active_tasks:
                    completed_tasks, _ = await asyncio.wait(
                        active_tasks, return_when=asyncio.FIRST_COMPLETED
                    )
                    # Handle exceptions in completed tasks and remove them from the active_tasks set.
                    for task in completed_tasks:
                        if exc := task.exception():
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

            AppLogger.info("Indexing completed. Errors: %s", errors_count)
        except Exception as exc:
            AppLogger.exception("Failed to index vectors due to error: %s", str(exc))
            raise IndexingError(description=f"Failed to index vectors: {str(exc)}") from exc
