from ..exception.custom_exceptions import CommandExecutionError as CommandExecutionError
from typing import Union

class CommandService:
    @staticmethod
    def execute_command(command: Union[str, list[str]]) -> str: ...
    @staticmethod
    def convert_command_to_list(command: str) -> list[str]: ...
    @staticmethod
    def remove_markdown(command_string: str) -> str: ...
