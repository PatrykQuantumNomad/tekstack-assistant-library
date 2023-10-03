from ...util.logger import AppLogger as AppLogger
from .text_extraction_interface import BaseTextExtractor as BaseTextExtractor
from typing import List

class PDFTextExtractor(BaseTextExtractor):
    @property
    def supported_file_types(self) -> List[str]: ...
    def extract_text(self, file_path: str) -> str: ...
