"""
Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.

Description: Unit test for the commands module.
"""

import subprocess
from unittest.mock import patch

import pytest
from pytest_mock import MockerFixture

from src.tekstack_assistant.exception.custom_exceptions import CommandExecutionError
from src.tekstack_assistant.service.commands_service import CommandService


def test_execute_command_success(mocker: MockerFixture):
    """Tests the scenario when execute_command returns success."""

    # Patch the 'subprocess.run' function
    mock = mocker.patch("subprocess.run")

    # Set return values for the mocked function
    mock.return_value.returncode = 0
    mock.return_value.stdout = "Successful command execution"

    command = ["echo", "Hello, World!"]

    # Call the function with test data
    result = CommandService.execute_command(command)

    # Assert that the mocked function was called with the correct arguments
    mock.assert_called_once_with(command, capture_output=True, text=True, check=True)

    # Assert that the function returned the correct result
    assert result == "Successful command execution"


def test_execute_command_failure(mocker: MockerFixture):
    """Tests the scenario when execute_command raises an error."""

    # Patch the 'subprocess.run' function
    mock = mocker.patch("subprocess.run")

    # Set up the exception to be raised when the mock is called
    error_message = "command execution failed"
    mock.side_effect = subprocess.CalledProcessError(
        1, ["echo", "Hello, World!"], output=error_message
    )

    command = ["echo", "Hello, World!"]

    # Assert that the correct exception is raised with the expected message
    with pytest.raises(CommandExecutionError) as exc_info:
        # Call the function with test data
        CommandService.execute_command(command)

    assert (
        str(exc_info.value)
        == f"Error: Command '{' '.join(command)}' returned non-zero exit status 1. Error: None"
    )

    # Assert that the mocked function was called with the correct arguments
    mock.assert_called_once_with(command, capture_output=True, text=True, check=True)


def test_clean_command_string():
    """Test if clean_command_string correctly cleans the command string."""
    command_string = "` kubectl get namespaces `\n"
    expected_output = "kubectl get namespaces"
    assert CommandService.remove_markdown(command_string) == expected_output


def test_convert_command_content_to_list():
    """Test if convert_command_content_to_list correctly parses a command string into a list."""
    command_content = "```kubectl get namespaces```"
    expected_output = ["kubectl", "get", "namespaces"]
    assert CommandService.convert_command_to_list(command_content) == expected_output


def test_execute_command_with_invalid_command():
    """Test if execute_command raises a CommandExecutionError when given an invalid command."""
    command_service = CommandService()
    command = "Sorry, but I can't assist with that."

    # An exception of type CommandExecutionError is expected to be raised
    with pytest.raises(CommandExecutionError):
        command_service.execute_command(command)
