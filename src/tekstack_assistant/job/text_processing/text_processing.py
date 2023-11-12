"""
This module provides the text processing implementation for processing text from files.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""

import os
import traceback
from typing import Any, Dict, Generator, List, Union

from ...util.logger import AppLogger
from ..embeddings.jsonl_job_schema import RequestJSONLSchema
from .registry import text_processing_component_registry
from .text_processing_interface import BaseTextProcessing


class FileTextProcessing(BaseTextProcessing):
    """
    A class for integrated text extraction and chunking from files.

    This class offers methods to extract text from files using registered text extractors and then
    chunk the extracted text into smaller pieces.
    The processed chunks are saved using the provided output handler.
    """

    def __init__(self, config_or_file: Union[Dict[str, Any], str]) -> None:
        super().__init__()

        if isinstance(config_or_file, str):
            config = self.load_config(config_or_file)
        else:
            config = config_or_file

        # Fetch the extractor, chunker, and output handler from the TextProcessingComponentRegistry
        self.extractor = text_processing_component_registry.get_extractor(
            config["extractor_name"], config["extractor_config"]
        )
        if not self.extractor:
            raise ValueError(f"No text extractor registered with name: {config['extractor_name']}")

        self.chunker = text_processing_component_registry.get_chunker(
            config["chunker_name"], config["chunker_config"]
        )

        self.output_handler = text_processing_component_registry.get_output_handler(
            config["output_handler_name"], config["output_handler_config"]
        )
        if not self.output_handler:
            raise ValueError(
                f"No output handler registered with name: {config['output_handler_name']}"
            )

        self.model = config["model"]

    def process(self, source: str) -> None:
        """
        Extract and chunk text from a given file and generate JSON files for each chunk.".

        Args:
            source (str): The path to the file from which text needs to be extracted.
        """

        AppLogger.info("Processing file %s", source)

        for chunk_data in self.extract_and_chunk(source):
            AppLogger.info("Saving chunked data")
            self.save_chunk_data(chunk_data)

    def process_directory(self, directory_path: str) -> None:
        """
        Process all PDF files in a given directory.

        Args:
            directory_path (str): The path to the directory containing PDF files.
        """

        supported_types = self.extractor.supported_file_types

        # Get a sorted list of specified type files in the data directory
        file_paths: List[str] = sorted(
            [
                os.path.join(directory_path, x)
                for x in os.listdir(directory_path)
                if os.path.splitext(x)[1] in supported_types
            ]
        )

        # Process each file
        for file_path in file_paths:
            try:
                self.process(file_path)
            except Exception as exc:
                # Log or handle the error if a specific PDF fails to process
                AppLogger.exception("Failed to process %s due to error: %s", file_path, str(exc))
                AppLogger.error("Stack trace: %s", traceback.format_exc())

    def extract_and_chunk(self, file_path: str) -> Generator[Dict[str, Any], None, None]:
        """
        Extract and chunk text from a given file.

        Args:
            file_path (str): The path to the file from which text needs to be extracted.

        Yields:
            Dict[str, Any]: A dictionary containing chunked text data.
        """

        AppLogger.info("Extracting text from %s", file_path)

        extracted_text = self.extractor.extract_text(file_path)

        AppLogger.info("Chunking extracted text from %s", file_path)

        chunks = self.chunker.chunk(extracted_text)

        for idx, chunk in enumerate(chunks):
            data = {
                "row_id": idx + 1,
                "model": self.model,
                "input": chunk,
                "name": os.path.basename(file_path),
                "chunk_id": idx + 1,
            }
            yield data

    def save_chunk_data(self, chunk_data: Dict[str, Any]) -> None:
        """
        Serialize and save chunk data.

        Args:
            chunk_data (Dict[str, Any]): The chunk data to serialize and save.
        """
        schema = RequestJSONLSchema()
        json_data: Dict[str, Any] = schema.dump(chunk_data, many=False)  # type: ignore
        self.output_handler.save(json_data)
