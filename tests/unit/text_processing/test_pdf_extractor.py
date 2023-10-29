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
SAMPLE_TEXT = b"Sample text from a valid PDF."


def test_successful_text_extraction():
    """
    Test successful text extraction from a valid PDF file.
    """
    # Mock the textract.process method to return sample text
    with patch(
        "src.tekstack_assistant.job.text_processing.pdf_extractor.textract.process",
        return_value=SAMPLE_TEXT,
    ):
        extractor = PDFTextExtractor()
        extracted_text = extractor.extract_text(VALID_PDF_PATH)
        assert extracted_text == SAMPLE_TEXT.decode("utf-8")


def test_failed_text_extraction():
    """
    Test text extraction failure from an invalid PDF file.
    """
    # Mock the textract.process method to raise an exception
    with patch(
        "src.tekstack_assistant.job.text_processing.pdf_extractor.textract.process",
        side_effect=Exception("Extraction Error"),
    ):
        extractor = PDFTextExtractor()
        with pytest.raises(ValueError, match=r"Failed to extract text from"):
            extractor.extract_text(INVALID_PDF_PATH)
