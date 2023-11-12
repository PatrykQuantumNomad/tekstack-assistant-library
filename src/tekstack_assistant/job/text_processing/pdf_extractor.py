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

from typing import Any, Dict, List, Optional, Set, Tuple

from pypdf import PdfReader
from pypdf.errors import PdfReadError

from ...util.logger import AppLogger
from .text_extraction_interface import BaseTextExtractor


class PDFTextExtractor(BaseTextExtractor):
    """
    A class for extracting text from PDF files.

    This class provides a method to extract text from PDF files. It implements the
    `BaseTextExtractor` interface, ensuring consistent interaction with other parts of the
    application.
    """

    def __init__(
        self,
        skip_ranges: Optional[List[Tuple[int, int]]] = None,
        y_threshold: Optional[float] = None,
        password: str = "",
    ) -> None:
        """
        Constructor for the `PDFTextExtractor` class.

        Args:
            skip_ranges (Optional[List[Tuple[int, int]]]): A list of page ranges to skip.
            y_threshold (Optional[float]): The y-coordinate max to read, and ignore below.
            password: (str): The PDF password
        """
        super().__init__()
        self.skip_ranges = skip_ranges
        self.y_threshold = y_threshold
        self.password = password

    @property
    def supported_file_types(self) -> List[str]:
        """
        List of supported file extensions.

        Returns:
            List[str]: A list of supported file extensions.
        """
        return [".pdf"]

    def extract_text(
        self,
        file_path: str,
    ) -> str:
        """
        Extract text from a PDF file.

        Args:
            file_path (str): Path to the PDF file.

        Returns:
            str: Extracted text.

        Raises:
            FileNotFoundError: If the PDF file cannot be found.
            PdfReadError: If there's an issue reading the PDF.
        """
        try:
            AppLogger.info("Extracting text from %s", file_path)

            # Calculate total number of pages in the PDF
            total_pages = self.get_pdf_page_count(file_path)

            # Compute the list of pages to skip based on the provided ranges
            pages_to_skip: Set[int] = self.calculate_pages_to_skip(total_pages)

            # Create a list of pages to extract by excluding the pages in pages_to_skip
            pages_to_extract = [i for i in range(total_pages) if i not in pages_to_skip]

            # Extract text from the specified pages
            return self.extract_page_text(file_path, pages_to_extract)
        except FileNotFoundError as exc:
            AppLogger.exception("PDF file not found: %s", file_path)
            raise exc
        except PdfReadError as exc:
            AppLogger.exception("Error reading PDF file %s: %s", file_path, str(exc))
            raise exc
        except Exception as exc:
            AppLogger.exception(
                "Unexpected error during text extraction from %s: %s", file_path, str(exc)
            )
            raise exc

    def calculate_pages_to_skip(self, total_pages: int) -> Set[int]:
        """
        Calculate pages to skip based on the provided ranges.

        Args:
            total_pages (int): Total number of pages in the PDF.

        Returns:
            Set[int]: Set of page numbers to skip.
        """
        pages_to_skip = set()
        if self.skip_ranges:
            for start, end in self.skip_ranges:
                pages_to_skip.update(range(start, min(end + 1, total_pages)))
        return pages_to_skip

    def get_pdf_page_count(self, file_path: str) -> int:
        """
        Get total number of pages in a PDF.

        Args:
            file_path (str): Path to the PDF file.

        Returns:
            int: Total number of pages.

        Raises:
            PdfReadError: If there's an issue reading the PDF.
        """
        try:
            reader = PdfReader(stream=file_path)
            if reader.is_encrypted:
                reader.decrypt(password=self.password)
            return len(reader.pages)
        except PdfReadError as exc:
            AppLogger.exception("Error reading PDF %s for page count: %s", file_path, str(exc))
            raise exc

    def extract_page_text(self, file_path: str, pages_to_extract: List[int]) -> str:
        """
        Extract text from specific pages of a PDF.

        Args:
            file_path (str): Path to the PDF file.
            pages_to_extract (List[int]): Page numbers to extract text from.

        Returns:
            str: Extracted text.

        Raises:
            PdfReadError: If there's an issue reading the PDF.
        """

        parts: List[str] = []

        def visitor_text(
            text: str,
            user_matrix: List[float],
            tm_matrix: List[float],
            font_dict: Dict[Any, Any],
            font_size: float,
        ):
            # If y_threshold is not set or the text's y-coordinate is above the threshold
            if self.y_threshold is None or tm_matrix[5] > self.y_threshold:
                parts.append(text)

        try:
            reader = PdfReader(stream=file_path)

            if reader.is_encrypted:
                reader.decrypt(password=self.password)

            for page_num in pages_to_extract:
                page = reader.pages[page_num]
                page.extract_text(visitor_text=visitor_text)

            return "".join(parts)
        except PdfReadError as exc:
            AppLogger.exception(
                "Error reading PDF file %s for text extraction: %s", file_path, str(exc)
            )
            raise exc
