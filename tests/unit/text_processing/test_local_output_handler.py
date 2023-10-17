"""
Description: Unit test for the LocalOutputHandler.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""
import json
import os

import pytest
from _pytest._py.path import LocalPath

from src.tekstack_assistant.job.text_processing.text_processing_output import LocalOutputHandler


@pytest.fixture
def setup_local_output_handler(tmpdir: LocalPath) -> LocalOutputHandler:
    """Fixture to setup and return a LocalOutputHandler instance."""
    output_dir = tmpdir.strpath
    return LocalOutputHandler(output_dir)


def test_unique_filenames(setup_local_output_handler: LocalOutputHandler):
    """Test the unique filename generation method."""
    handler = setup_local_output_handler

    # Test unique filename generation
    filename1 = handler.generate_unique_filename()
    filename2 = handler.generate_unique_filename()
    assert filename1 != filename2


def test_filename_prefix(setup_local_output_handler: LocalOutputHandler):
    """Test the filename prefix generation method."""
    handler = setup_local_output_handler
    prefix = "test_prefix"
    filename = handler.generate_unique_filename(prefix)
    assert filename.startswith(os.path.join(handler.output_dir, prefix))


def test_local_output_handler(setup_local_output_handler: LocalOutputHandler):
    """Test the LocalOutputHandler class."""

    # Setup
    handler = setup_local_output_handler
    sample_data = {"key": "value"}

    # Test saving data
    handler.save(sample_data)

    # Assert that the file was created
    assert os.path.exists(handler.current_file)

    # Read the content of the file
    with open(handler.current_file, "r", encoding="utf-8") as f:
        content = f.read().strip()

    # Assert that the content matches the saved data
    assert json.loads(content) == sample_data


def test_file_content_structure(setup_local_output_handler: LocalOutputHandler):
    """Test the file content structure."""
    handler = setup_local_output_handler
    sample_data = {"key": "value"}
    handler.save(sample_data)

    with open(handler.current_file, "r", encoding="utf-8") as f:
        content = f.read().strip()
        loaded_data = json.loads(content)

    assert isinstance(loaded_data, dict)
    assert "key" in loaded_data


def test_multiple_saves(setup_local_output_handler: LocalOutputHandler):
    """Test saving multiple data entries."""
    handler = setup_local_output_handler
    data_entries = [{"key1": "value1"}, {"key2": "value2"}]

    for entry in data_entries:
        handler.save(entry)

    with open(handler.current_file, "r", encoding="utf-8") as f:
        lines = f.readlines()

    assert len(lines) == len(data_entries)
    for line, entry in zip(lines, data_entries):
        assert json.loads(line.strip()) == entry
