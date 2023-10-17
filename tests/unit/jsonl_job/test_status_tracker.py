"""
Description: Unit test for the StatusTracker.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""
import logging
from datetime import datetime

import pytest

from src.tekstack_assistant.job.embeddings.job_config import StatusTracker


@pytest.fixture
def status_tracker() -> StatusTracker:
    """Return a StatusTracker fixture."""
    return StatusTracker()


def test_initial_status(status_tracker: StatusTracker):
    """Test the initial status of the tracker."""
    assert status_tracker.total_requests == 0
    assert status_tracker.successful_requests == 0
    assert status_tracker.retried_requests == 0
    assert status_tracker.failed_requests == 0
    assert status_tracker.start_time is None
    assert status_tracker.end_time is None


def test_log_successful_request(status_tracker: StatusTracker):
    """Test logging a successful request."""
    status_tracker.log_successful_request()
    assert status_tracker.successful_requests == 1


def test_log_retried_request(status_tracker: StatusTracker):
    """Test logging a retried request."""
    status_tracker.log_retried_request()
    assert status_tracker.retried_requests == 1


def test_log_failed_request(status_tracker: StatusTracker):
    """Test logging a failed request."""
    status_tracker.log_failed_request()
    assert status_tracker.failed_requests == 1


def test_start_end_job(status_tracker: StatusTracker):
    """Test starting and ending a job."""
    status_tracker.start_job()
    assert isinstance(status_tracker.start_time, datetime)
    assert status_tracker.end_time is None

    status_tracker.end_job()
    assert isinstance(status_tracker.end_time, datetime)


def test_log_status(status_tracker: StatusTracker, caplog: pytest.LogCaptureFixture):
    """Test logging the status."""
    with caplog.at_level(logging.INFO):
        status_tracker.log_status(logging.getLogger())

    assert "Total Requests:" in caplog.text
    assert "In progress:" in caplog.text
    assert "Successful Requests:" in caplog.text
    assert "Retried Requests:" in caplog.text
    assert "Failed Requests:" in caplog.text
    assert "Status:" in caplog.text


def test_logging_without_activity(status_tracker: StatusTracker, caplog: pytest.LogCaptureFixture):
    """Test logging without any activity."""
    with caplog.at_level(logging.INFO):
        status_tracker.log_status(logging.getLogger())
    assert "Total Requests: 0" in caplog.text
    assert "Successful Requests: 0" in caplog.text
    assert "Retried Requests: 0" in caplog.text
    assert "Failed Requests: 0" in caplog.text


def test_logging_after_only_failures(
    status_tracker: StatusTracker, caplog: pytest.LogCaptureFixture
):
    """Test logging after only failed requests."""
    status_tracker.log_failed_request()
    status_tracker.log_failed_request()
    with caplog.at_level(logging.INFO):
        status_tracker.log_status(logging.getLogger())
    assert "Total Requests: 2" in caplog.text
    assert "Successful Requests: 0" in caplog.text
    assert "Retried Requests: 0" in caplog.text
    assert "Failed Requests: 2" in caplog.text
