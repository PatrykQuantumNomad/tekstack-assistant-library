"""
Unit test for the PDF text extractor class.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""
from unittest.mock import patch

import pytest

from src.tekstack_assistant.job.text_processing.pdf_extractor import PDFTextExtractor

# Sample paths for test PDF files
VALID_PDF_PATH = "path/to/valid_sample.pdf"
INVALID_PDF_PATH = "path/to/invalid_sample.pdf"

# Sample text to be returned by the mock for textract.process
SAMPLE_TEXT = "Sample text from a valid PDF."

MULTI_PAGE_SAMPLE_TEXTS = (
    "Sample text from page 1.\n" "Sample text from page 2.\n" "Sample text from page 3."
)
MULTI_PAGE_MOCKED_PAGES = 3


def test_successful_text_extraction():
    """Test successful text extraction from a valid PDF file."""

    # Mock the extract_page_text method to return sample text for each page
    # and mock extract_pages to return a mocked number of pages
    with patch.object(
        PDFTextExtractor, "extract_page_text", return_value=SAMPLE_TEXT
    ), patch.object(
        PDFTextExtractor,
        "get_pdf_page_count",
        return_value=1,
    ):
        extractor = PDFTextExtractor()
        extracted_text = extractor.extract_text(VALID_PDF_PATH)

        # Verify the result after joining all the SAMPLE_TEXT for each page
        assert extracted_text == SAMPLE_TEXT


def test_failed_text_extraction():
    """Test text extraction failure from an invalid PDF file."""

    # Mock the extract_page_text method to raise an exception
    # and mock extract_pages to return a mocked number of pages
    with patch.object(
        PDFTextExtractor, "extract_page_text", side_effect=Exception("Extraction Error")
    ), patch.object(
        PDFTextExtractor,
        "get_pdf_page_count",
        return_value=1,
    ):
        extractor = PDFTextExtractor()
        with pytest.raises(Exception, match=r"Extraction Erro"):
            extractor.extract_text(INVALID_PDF_PATH)


def test_successful_multi_page_text_extraction():
    """Test successful text extraction from a PDF with multiple pages."""

    # Mock the extract_page_text method to return sample text for each page sequentially
    # and mock extract_pages to return a mocked number of pages
    with patch.object(
        PDFTextExtractor, "extract_page_text", return_value=MULTI_PAGE_SAMPLE_TEXTS
    ), patch.object(
        PDFTextExtractor,
        "get_pdf_page_count",
        return_value=3,
    ):
        extractor = PDFTextExtractor()
        extracted_text = extractor.extract_text(VALID_PDF_PATH)

        # Verify the result after joining all the SAMPLE_TEXT for each page
        assert extracted_text == MULTI_PAGE_SAMPLE_TEXTS
