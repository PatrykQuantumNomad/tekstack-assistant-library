"""
Integration Tests for PDFTextExtractor

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""
import os
import tempfile

from src.tekstack_assistant.job.text_processing.pdf_extractor import PDFTextExtractor

from .pdf_create import PDF


def test_pdf_extractor():
    """
    Test the functionality of the PDFTextExtractor.

    This test generates a sample PDF file with known content, then uses the PDFTextExtractor
    to retrieve the text from the PDF. The extracted text is then compared against the known
    content to ensure accuracy.
    """
    # Create PDF
    pdf = PDF()
    pdf.set_title("MacBeth")
    pdf.set_author("William Shakespeare")
    pdf.print_section(
        "Act 2, Scene 1 ",
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "macbeth.txt"),
    )

    # Create PDF Extractor
    extractor = PDFTextExtractor()

    # Create a temporary directory using the 'with' statement so it gets cleaned up automatically
    with tempfile.TemporaryDirectory() as tempdir:
        pdf_path = os.path.join(tempdir, "test_pdf.pdf")
        pdf.output(pdf_path)

        extracted_text = extractor.extract_text(pdf_path)

        assert extracted_text, "Extracted text is empty"
        assert (
            "Act 2, Scene 1" in extracted_text
        ), "Expected section title not found in extracted text"

        with open(
            os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "macbeth.txt"), "r"
        ) as f:
            original_text = f.read()
            assert (
                original_text in extracted_text
            ), "Cleaned original content not found in extracted text"


def test_pdf_extractor_skip_ranges():
    """Test the PDFTextExtractor's ability to skip specified page ranges."""

    # Create PDF
    pdf = PDF()
    pdf.set_title("Test PDF")
    pdf.set_author("Pappy Smith")
    for i in range(1, 11):
        pdf.print_section_text(
            f"Title Page {i}",
            f"This is Page {i} content",
        )

    extractor = PDFTextExtractor(skip_ranges=[(2, 3)])

    # Create a temporary directory using the 'with' statement so it gets cleaned up automatically
    with tempfile.TemporaryDirectory() as tempdir:
        pdf_path = os.path.join(tempdir, "test_pdf.pdf")
        pdf.output(pdf_path)

        extracted_text = extractor.extract_text(pdf_path)

        assert "Title Page 1" in extracted_text
        assert "Title Page 2" in extracted_text
        assert "Title Page 3" not in extracted_text
        assert "Title Page 4" not in extracted_text
        assert "Title Page 5" in extracted_text
        assert "Title Page 6" in extracted_text
        assert "Title Page 7" in extracted_text
        assert "Title Page 8" in extracted_text
        assert "Title Page 9" in extracted_text
        assert "Title Page 10" in extracted_text


def test_pdf_extractor_remove_footer():
    """Test the PDFTextExtractor's ability to remove footers from the extracted text."""

    FOOTER_TEXT = "Footer - Page 1"

    # Create PDF with footer
    pdf = PDF()
    pdf.set_title("Confidential Document")
    pdf.set_author("John Doe")
    pdf.print_section_text(
        "Introduction",
        "This is a confidential document of Translucent Computing Inc. "
        "This section provides an overview.",
    )

    # Create PDF Extractor
    extractor = PDFTextExtractor(y_threshold=26)

    # Create a temporary directory using the 'with' statement so it gets cleaned up automatically
    with tempfile.TemporaryDirectory() as tempdir:
        pdf_path = os.path.join(tempdir, "confidential_pdf.pdf")
        pdf.output(pdf_path)

        extracted_text = extractor.extract_text(pdf_path)

        assert FOOTER_TEXT not in extracted_text, "Footer was not removed from extracted text"


def test_sob_pdf():
    """Test skipping on a larger file and test the removing the footer."""
    extractor = PDFTextExtractor(skip_ranges=[(0, 129), (131, 990)], y_threshold=18)

    extracted_text = extractor.extract_text(
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "sob_master.pdf")
    )

    assert extracted_text is not None
    assert (
        "CONSULTATIONS AND VISITS\n FAMILY PRACTICE & PRACTICE IN GENERAL (00) \n" in extracted_text
    )
    assert "March 9, 2023 (effective April 1, 2023)" not in extracted_text
