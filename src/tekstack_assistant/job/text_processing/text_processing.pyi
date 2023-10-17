from ...util.logger import AppLogger as AppLogger
from ..embeddings.jsonl_job_schema import RequestJSONLSchema as RequestJSONLSchema
from .registry import text_processing_component_registry as text_processing_component_registry
from .text_processing_interface import BaseTextProcessing as BaseTextProcessing
from _typeshed import Incomplete
from typing import Any, Dict, Generator, Union

class FileTextProcessing(BaseTextProcessing):
    extractor: Incomplete
    chunker: Incomplete
    output_handler: Incomplete
    model: Incomplete
    def __init__(self, config_or_file: Union[Dict[str, Any], str]) -> None: ...
    def process(self, source: str) -> None: ...
    def process_directory(self, directory_path: str) -> None: ...
    def extract_and_chunk(self, file_path: str) -> Generator[Dict[str, Any], None, None]: ...
    def save_chunk_data(self, chunk_data: Dict[str, Any]) -> None: ...
