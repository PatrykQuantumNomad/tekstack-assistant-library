"""
JSONL Vector Parser Module

This module provides a parser specifically tailored for JSONL files containing vector data.
The primary class, `JSONLVectorParser`, reads a JSONL file, parses each line as a JSON object,
and extracts vector information to create instances of the `Vector` class.

Typical usage involves initializing the parser with the path to a JSONL file and then invoking
the `parse` method to retrieve a list of `Vector` instances.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""
import json
import uuid
from typing import Any, Dict, List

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
    """

    def __init__(self, file_path: str):
        """Initialize the JSONL parser.

        Args:
            file_path (str): Path to the JSONL file.
        """
        self.file_path = file_path

    def parse(self) -> List[BaseIndex]:
        """
        Parse the JSONL file and return a list of vectors.

        Returns:
            List[BaseIndex]: List of vectors extracted from the file.
        """
        lines = self._read_file()
        vectors = [self._parse_line(line) for line in lines]
        AppLogger.info("Parsed %s vectors from %s", len(vectors), self.file_path)
        return vectors

    def _read_file(self) -> List[str]:
        """Read the JSONL file and return its lines.

        Raises:
            IOError: If there's an issue reading the file.
        """
        try:
            with open(self.file_path, "r", encoding="utf-8") as jsonl_file:
                return jsonl_file.readlines()
        except IOError as exc:
            AppLogger.error("Error reading file %s : %s", self.file_path, str(exc))
            raise exc

    def _parse_line(self, line: str) -> BaseIndex:
        """Parse a single line from the JSONL file and return a Vector instance.

        Args:
            line (str): A line from the JSONL file.

        Returns:
            BaseIndex: A Vector instance extracted from the line.

        Raises:
            json.JSONDecodeError: If there's an issue parsing the JSON data.
            ValidationError: If the JSON data doesn't match the expected schema.
        """
        data = self._load_json(line)
        validated_data = self._validate_data(data)
        return Vector(
            index_id=str(uuid.uuid4()),
            embedding=validated_data["embedding"],
            metadata=validated_data.get("metadata", {}),
        )

    def _load_json(self, line: str) -> Dict[str, Any]:
        """Load a JSON object from a string.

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

    def _validate_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Validate a JSON object using the ResponseJSONLSchema.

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
