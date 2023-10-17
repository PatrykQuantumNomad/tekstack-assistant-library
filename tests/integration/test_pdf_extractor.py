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

        text = extractor.extract_text(pdf_path)

        assert text, "Extracted text is empty"
        assert "Act 2, Scene 1" in text, "Expected section title not found in extracted text"

        with open(
            os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "macbeth.txt"), "r"
        ) as f:
            original_text = f.read()
            assert original_text in text, "Original content not found in extracted text"
