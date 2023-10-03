from ..util.logger import AppLogger as AppLogger
from .jsonl_job_schema import RequestJSONLSchema as RequestJSONLSchema
from .registry import ConnectorRegistry as ConnectorRegistry
from .text_chunking_interface import AbstractTextChunker as AbstractTextChunker
from .text_processing_interface import AbstractTextProcessing as AbstractTextProcessing
from .text_processing_output import AbstractOutputHandler as AbstractOutputHandler
from _typeshed import Incomplete
from typing import Any, Dict, List

class FileTextProcessing(AbstractTextProcessing):
    extractor_cls: Incomplete
    extractor: Incomplete
    output_handler: Incomplete
    model: Incomplete
    chunker: Incomplete
    def __init__(self, extractor_name: str, chunker: AbstractTextChunker, output_handler: AbstractOutputHandler, model: str) -> None: ...
    def process(self, source: str) -> None: ...
    def process_directory(self, directory_path: str) -> None: ...
    def extract_and_chunk(self, file_path: str) -> List[Dict[str, Any]]: ...
    def save_chunk_data(self, chunk_data: List[Dict[str, Any]]) -> None: ...
