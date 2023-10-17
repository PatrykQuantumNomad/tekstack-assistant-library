"""
This module provides concrete output handlers for saving processed text chunks.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""
import datetime
import json
import os
import uuid
from typing import Any, Dict

from .text_processing_output_interface import BaseOutputHandler


class LocalOutputHandler(BaseOutputHandler):
    """
    Output handler for saving data to a local directory.

    This class provides a mechanism to save processed text chunks to a specified local directory.
    """

    def __init__(self, output_dir: str):
        """
        Initialize the LocalOutputHandler.

        Args:
            output_dir (str): The directory where the data should be saved.
        """
        self.output_dir = output_dir
        self.current_file = self.generate_unique_filename("text_processing")

    def save(self, data: Dict[str, Any]) -> None:
        """
        Append data to the current JSONL file in the local directory.

        This method serializes the provided data to a JSON string and appends it
        to the current JSONL file. Each data entry is written as a new line.

        Args:
            data (Dict[str, Any]): The data to save.
        """
        with open(self.current_file, "a", encoding="utf-8") as json_file:
            json_file.write(json.dumps(data) + "\n")

    def generate_unique_filename(self, prefix: str = "") -> str:
        """
        Generate a unique filename based on the current timestamp and a unique identifier.

        This method creates a filename by combining the current timestamp, a unique identifier
        (derived from UUID), and an optional prefix. The resulting filename has the format:
        `prefix_YYYYMMDDHHMMSS_uniqueID.jsonl`.

        Args:
            prefix (str, optional): A prefix to be added at the beginning of the generated filename.
                Defaults to an empty string.

        Returns:
            str: A unique filename string with the format `prefix_YYYYMMDDHHMMSS_uniqueID.jsonl`.
        """
        timestamp = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
        unique_id = uuid.uuid4().hex[:6]
        return os.path.join(self.output_dir, f"{prefix}_{timestamp}_{unique_id}.jsonl")


class GoogleStorageOutputHandler(BaseOutputHandler):
    """
    Output handler for saving data to a Google Storage bucket.
    """

    def __init__(self, bucket_name: str):
        """
        Initialize the GoogleStorageOutputHandler.

        Args:
            bucket_name (str): The name of the Google Storage bucket where the data should be saved.
        """
        self.bucket_name = bucket_name

    def save(self, data: Dict[str, Any]) -> None:
        """
        Save data to a Google Storage bucket.

        Args:
            data (Dict[str, Any]): The data to save.

        Raises:
            NotImplementedError: If the method is not implemented.
        """
        raise NotImplementedError("Not implemented.")

    def generate_unique_filename(self, prefix: str = "") -> str:
        """Generate a unique filename."""
        raise NotImplementedError("Not implemented.")
