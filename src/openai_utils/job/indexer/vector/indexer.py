"""
This module provides the core functionality for indexing vectors. It defines abstract base classes
for vector databases as well as the main VectorIndexer class that coordinates
the indexing process.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""

from abc import ABC, abstractmethod
from typing import List, cast

from ....model.index import Vector
from ....util.logger import AppLogger
from ..indexer_interface import BaseIndexer
from ..parser_interface import BaseFileParser


class BaseVectorDatabase(ABC):
    """Abstract base class for vector databases."""

    @abstractmethod
    def setup(self) -> None:
        """Setup the database before indexing."""

        raise NotImplementedError("Subclasses must implement this method.")

    @abstractmethod
    def add_vectors(self, vectors: List[Vector]) -> None:
        """Add a list of vector to the database.

        Args:
            vectors (List[Vector]): The list of vectors to add.
        """
        raise NotImplementedError("Subclasses must implement this method.")


class VectorIndexer(BaseIndexer):
    """Handles the indexing of vectors from a JSONL file to a vector database.

    This class is responsible for coordinating the parsing of vectors from a given file
    and subsequently indexing these vectors into a specified database.

    Attributes:
        parser (BaseFileParser): Instance responsible for parsing vectors from a file.
        database (BaseVectorDatabase): Instance responsible for indexing vectors into a database.
    """

    def __init__(self, parser: BaseFileParser, database: BaseVectorDatabase):
        """Initialize the vector indexer.

        Args:
            parser (FileParser[Vector]): The JSONL Vector parser instance.
            database (BaseVectorDatabase): The vector database instance.
        """
        super().__init__()

        self.parser = parser
        self.database = database

        AppLogger.info(
            "Initializing vector indexer, with parser: %s, database: %s",
            self.parser,
            self.database,
        )

    def index(self) -> None:
        """
        Index vectors from the file to the vector database.

        Parses vectors from the file using the provided parser and then indexes these vectors
        into the database using the provided database instance.

        Raises:
            Exception: If there's an error during the indexing process.
        """

        try:
            # Parse vectors from the file
            vectors: List[Vector] = cast(List[Vector], self.parser.parse())

            if len(vectors) > 0:
                # Setup the database
                self.database.setup()

                # Index vectors into the database
                self.database.add_vectors(vectors)

                AppLogger.info("Indexed %d vectors", len(vectors))
            else:
                AppLogger.info("No vectors to index")
        except Exception as exc:
            AppLogger.exception("Failed to index vectors due to error: %s", str(exc))
            raise exc
