from .custom_exceptions import Error as Error
from _typeshed import Incomplete
from fastapi import FastAPI as FastAPI, Request as Request
from fastapi.responses import JSONResponse
from typing import Callable, Type, Union

class CustomJSONResponse(JSONResponse):
    def __init__(self, status_code: int, name: str, description: str) -> None: ...

class ErrorHandler:
    app: Incomplete
    def __init__(self, app: FastAPI) -> None: ...
    def add_exception_handler(self, exception: Union[int, Type[Exception]], handler: Callable) -> None: ...
    def register_default_handlers(self) -> None: ...
