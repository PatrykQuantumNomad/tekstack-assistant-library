"""
This module provides a parser for JSONL files to extract vectors for indexing.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""
import json
import uuid
from typing import Any, AsyncGenerator, Dict, List

from aiofile import async_open
from marshmallow import ValidationError

from ....job.embeddings.jsonl_job_schema import ResponseJSONLSchema
from ....model.index import BaseIndex, Vector
from ....util.logger import AppLogger
from ..parser_interface import BaseFileParser


class JSONLVectorParser(BaseFileParser):
    """
    Parser for JSONL files to extract vectors.

    This class is responsible for reading a JSONL file, parsing each line as a JSON object,
    and extracting vector information to create Vector instances.

    Attributes:
        file_path (str): Path to the JSONL file.
        chunk_size (int): The number of vectors to yield at a time.
    """

    def __init__(self, file_path: str, chunk_size: int = 100):
        """
        Initialize the JSONL parser.

        Args:
            file_path (str): Path to the JSONL file.
            chunk_size (int, optional): The number of vectors to yield at a time. Defaults 100.
        """
        self.file_path = file_path
        self.chunk_size = chunk_size

    async def parse(self) -> AsyncGenerator[List[BaseIndex], None]:
        """
        Asynchronously parse the file and yield lists of indexable objects.

        Yields:
            List[BaseIndex]: A list of indexable objects extracted from a portion of the file.
        """
        chunk: List[BaseIndex] = []

        async for line in self._read_file():
            vector = await self._parse_line(line)
            chunk.append(vector)
            if len(chunk) == self.chunk_size:
                yield chunk
                chunk = []
        if chunk:
            yield chunk

    async def _read_file(self) -> AsyncGenerator[str, None]:
        """
        Asynchronously read lines from the JSONL file.

        Yields:
            str: A line from the JSONL file.

        Raises:
            IOError: If there's an issue reading the file.
        """
        try:
            async with async_open(self.file_path, mode="r", encoding="utf-8") as afp:
                async for line in afp:
                    yield line.strip()  # type: ignore
        except IOError as exc:
            AppLogger.error("Error reading file %s : %s", self.file_path, str(exc))
            raise exc

    async def _parse_line(self, line: str) -> BaseIndex:
        """
        Asynchronously parse a single line from the JSONL file and return a Vector instance.

        Args:
            line (str): A line from the JSONL file.

        Returns:
            BaseIndex: A Vector instance extracted from the line.
        """
        data = await self._load_json(line)
        validated_data = await self._validate_data(data)

        # Extract metadata keys from ResponseJSONLSchema
        metadata_keys = set(ResponseJSONLSchema().fields.keys()) - {"embedding", "row_id"}
        metadata = {key: validated_data[key] for key in metadata_keys}

        return Vector(
            index_id=str(uuid.uuid4()),
            embedding=validated_data["embedding"],
            metadata=metadata,
        )

    async def _load_json(self, line: str) -> Dict[str, Any]:
        """
        Asynchronously load a JSON object from a string.

        Args:
            line (str): A string containing a JSON object.

        Returns:
            Dict[str, Any]: The loaded JSON object.

        Raises:
            json.JSONDecodeError: If there's an issue parsing the JSON data.
        """
        try:
            return json.loads(line)
        except json.JSONDecodeError as exc:
            AppLogger.error("Error parsing JSON from file %s : %s", self.file_path, str(exc))
            raise exc

    async def _validate_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate a JSON object using the ResponseJSONLSchema.

        Args:
            data (Dict[str, Any]): A JSON object.

        Returns:
            Dict[str, Any]: The validated JSON object.

        Raises:
            ValidationError: If the JSON data doesn't match the expected schema.
        """
        schema = ResponseJSONLSchema()
        try:
            return schema.load(data, many=False)  # type: ignore
        except ValidationError as exc:
            AppLogger.error("Validation error for data in file %s : %s", self.file_path, str(exc))
            raise exc
