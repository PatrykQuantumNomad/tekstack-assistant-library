from ....job.embeddings.jsonl_job_schema import ResponseJSONLSchema as ResponseJSONLSchema
from ....model.index import BaseIndex as BaseIndex, Vector as Vector
from ....util.logger import AppLogger as AppLogger
from ..parser_interface import BaseFileParser as BaseFileParser
from _typeshed import Incomplete
from typing import AsyncGenerator, List

class JSONLVectorParser(BaseFileParser):
    file_path: Incomplete
    chunk_size: Incomplete
    def __init__(self, file_path: str, chunk_size: int = ...) -> None: ...
    async def parse(self) -> AsyncGenerator[List[BaseIndex], None]: ...
