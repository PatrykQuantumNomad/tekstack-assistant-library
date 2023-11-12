from fpdf import FPDF


class PDF(FPDF):
    """
    Class representing a PDF document.

    This class extends the base functionality provided by the FPDF class,
    adding methods for adding headers, footers and chapters to the PDF document.

    Attributes:
        title (str): The title of the document, displayed in the header.
    """

    def header(self) -> None:
        """
        Add a header to the PDF document.

        This method is called automatically by FPDF on each new page.
        """
        # Set the font for the header (helvetica, bold, size 15)
        self.set_font("helvetica", "B", 15)
        # Calculate the width of the title and center it
        width = self.get_string_width(self.title) + 6
        self.set_x((210 - width) / 2)
        # Add a cell with the title
        self.cell(width, 9, self.title, new_x="LMARGIN", new_y="NEXT", align="C")
        # Add a line break
        self.ln(10)

    def footer(self) -> None:
        """
        Add a footer to the PDF document.

        This method is called automatically by FPDF on each new page.
        """
        # Position the footer 1.5 cm from the bottom
        self.set_y(-15)
        # Set the font for the footer (helvetica, italic, size 8)
        self.set_font("helvetica", "I", 8)
        # Set the text color to gray
        self.set_text_color(128)  # RGB
        # Print the page number
        self.cell(0, 10, f"Footer - Page {self.page_no()}", align="C")

    def section_title(self, label: str) -> None:
        """
        Add a section title to the PDF document.

        Args:
            label (str): The section title.
        """
        # Set the font for the chapter title (helvetica, normal, size 12)
        self.set_font("helvetica", "", 12)
        # Add a cell with the chapter title
        self.cell(0, 6, label, new_x="LMARGIN", new_y="NEXT", align="L")
        # Add a line break
        self.ln(4)

    def section_body(self, filepath: str) -> None:
        """
        Add the body of a section to the PDF document.

        Args:
            filepath (str): The path to a text file containing the section text.
        """
        # Read the text file
        with open(filepath, "rb") as fh:
            txt = fh.read().decode("latin-1")
        # Set the font for the chapter body (Times, normal, size 12)
        self.set_font("Times", size=12)
        # Print the text, adding a new line after each sentence
        self.multi_cell(0, 5, txt)
        # Add a line break
        self.ln()
        # Print "end of excerpt" in italics
        self.set_font(style="I")
        self.cell(0, 5, "(end of excerpt)")

    def section_body_text(self, text: str) -> None:
        """
        Add the body of a section to the PDF document.

        Args:
            text (str): The section text.
        """
        # Set the font for the chapter body (Times, normal, size 12)
        self.set_font("Times", size=12)
        # Print the text, adding a new line after each sentence
        self.multi_cell(0, 5, text)
        # Add a line break
        self.ln()
        # Print "end of excerpt" in italics
        self.set_font(style="I")
        self.cell(0, 5, "(end of excerpt)")

    def print_section(self, title: str, filepath: str):
        """
        Add a chapter to the PDF document.

        Args:
            title (str): The chapter title.
            filepath (str): The path to a text file containing the section text.
        """
        # Add a new page
        self.add_page()
        # Add the section title and body
        self.section_title(title)
        self.section_body(filepath)

    def print_section_text(self, title: str, text: str):
        """
        Add a chapter to the PDF document.

        Args:
            title (str): The chapter title.
            text (str): The section text.
        """
        # Add a new page
        self.add_page()
        # Add the section title and body
        self.section_title(title)
        self.section_body_text(text)
