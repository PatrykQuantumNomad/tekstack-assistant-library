"""
PDF Text Extraction Module

This module provides a `PDFTextExtractor` class that implements the `BaseTextExtractor` interface
for extracting text from PDF files. Upon module import, the `PDFTextExtractor` is automatically
registered with the `ConnectorRegistry` to allow for easy access and usage in other parts of the
application.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""

from typing import List

import textract

from ...util.logger import AppLogger
from .text_extraction_interface import BaseTextExtractor


class PDFTextExtractor(BaseTextExtractor):
    """
    A class for extracting text from PDF files.

    This class provides a method to extract text from PDF files. It implements the
    `BaseTextExtractor` interface, ensuring consistent interaction with other parts of the
    application.
    """

    @property
    def supported_file_types(self) -> List[str]:
        """
        List of supported file extensions.

        Returns:
            List[str]: A list of supported file extensions.
        """
        return [".pdf"]

    def extract_text(self, file_path: str) -> str:
        """
        Extract text from a given PDF file.

        Args:
            file_path (str): The path to the PDF file from which text needs to be extracted.

        Returns:
            str: Extracted text from the PDF file.
        """
        try:
            AppLogger.info("Extracting text from %s", file_path)

            # Extract the raw text from the PDF using textract's pdfminer method
            text: bytes = textract.process(file_path, method="pdfminer")
            return text.decode("utf-8")
        except Exception as exc:
            AppLogger.exception("Error extracting text from %s: %s", file_path, str(exc))
            raise ValueError(f"Failed to extract text from {file_path}") from exc
