"""
Utils for processing terminal commands.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""
import shlex
import subprocess
from typing import Union

from ..exception.custom_exceptions import CommandExecutionError


class CommandService:
    """Utility class for processing terminal commands."""

    @staticmethod
    def execute_command(command: Union[str, list[str]]) -> str:
        """Execute a command in a subprocess and return its output.

        Args:
            command (Union[str, List[str]]): A command to be executed. If a string is given,
                                        it is split by spaces.
                                        If a list is given, it is assumed to already be split.
                                        Example: ["kubectl", "get", "pv", "|", "wc", "-l"]
                                        Example: ["kubectl", "get", "namespaces"]

        Returns:
            str: The output of the executed command if successful.

        Raises:
            CommandExecutionError: If an error occurs during command execution.
        """
        if isinstance(command, str):
            command = command.split()
        try:
            if "|" in command:
                # Split the command into parts around the pipe, if it is present
                command_parts = [part.split() for part in " ".join(command).split("|")]
                process1 = subprocess.Popen(command_parts[0], stdout=subprocess.PIPE)
                process2 = subprocess.Popen(
                    command_parts[1], stdin=process1.stdout, stdout=subprocess.PIPE
                )
                process1.stdout.close()  # Allow process1 to receive a SIGPIPE if process2 exits.
                output = process2.communicate()[0].decode()
                if process2.returncode != 0:
                    raise subprocess.CalledProcessError(process2.returncode, command_parts[1])
                return output.strip()
            else:
                result = subprocess.run(command, capture_output=True, text=True, check=True)
                return result.stdout.strip()
        except subprocess.CalledProcessError as exc:
            raise CommandExecutionError(
                f"Error: Command '{' '.join(command)}' "
                f"returned non-zero exit status {exc.returncode}. "
                f"Error: {exc.stderr}"
            ) from exc
        except Exception as exc:
            raise CommandExecutionError(
                f"Error: Unexpected error occurred while "
                f"executing command '{' '.join(command)}'. {str(exc)}"
            ) from exc

    @staticmethod
    def convert_command_to_list(command: str) -> list[str]:
        """Convert a command string to a command list.

        Args:
            command (str): String command with possible markdown delimiters (```), spaces and newlines.

        Returns:
            list[str]: A list where each item is a part of the command to be run.
        """

        # Clean the command string
        command_str = CommandService.remove_markdown(command)

        return shlex.split(command_str)

    @staticmethod
    def remove_markdown(command_string: str) -> str:
        """Clean the command string.
        Remove leading/trailing markdown delimiters (```), spaces and newlines.

        Args:
            command_string (str): The command string to clean.

        Returns:
            str: Cleaned command string.
        """
        return command_string.strip("` \n").strip()
