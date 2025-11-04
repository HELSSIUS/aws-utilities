#!/usr/bin/env python3
"""Test script for the Lambda copier utility.

This module contains unit tests for the LambdaCopier class.
"""

import logging
from unittest.mock import MagicMock, patch

import pytest

from lambda_copier import LambdaCopier, setup_logging


class TestLambdaCopier:
    """Test cases for LambdaCopier class."""

    @patch("boto3.Session")
    def test_init(self, mock_session: MagicMock) -> None:
        """Test LambdaCopier initialization."""
        mock_client = MagicMock()
        mock_session.return_value.client.return_value = mock_client

        copier = LambdaCopier(region="us-west-2", profile="developers-265558500464")
        assert copier.region == "us-west-2"
        assert copier.profile == "developers-265558500464"
        mock_session.assert_called_once_with(profile_name="developers-265558500464")

    @patch("boto3.Session")
    def test_init_default_region(self, mock_session: MagicMock) -> None:
        """Test LambdaCopier initialization with default region."""
        mock_client = MagicMock()
        mock_session.return_value.client.return_value = mock_client

        copier = LambdaCopier()
        assert copier.region == "us-east-1"
        assert copier.profile is None
        mock_session.assert_called_once_with()

    @patch("boto3.Session")
    def test_get_function_configuration_success(self, mock_session: MagicMock) -> None:
        """Test successful function configuration retrieval."""
        # Setup mocks
        mock_client = MagicMock()
        mock_session.return_value.client.return_value = mock_client
        mock_client.get_function_configuration.return_value = {
            "FunctionName": "test-function",
            "Runtime": "python3.9",
            "Handler": "lambda_function.lambda_handler",
            "Role": "arn:aws:iam::123456789012:role/test-role",
            "Timeout": 30,
            "MemorySize": 128,
        }

        copier = LambdaCopier()
        result = copier.get_function_configuration("test-function")

        assert result["FunctionName"] == "test-function"
        assert result["Runtime"] == "python3.9"
        mock_client.get_function_configuration.assert_called_once_with(FunctionName="test-function")

    @patch("boto3.Session")
    def test_get_function_code_url_success(self, mock_session: MagicMock) -> None:
        """Test successful function code URL retrieval."""
        # Setup mocks
        mock_client = MagicMock()
        mock_session.return_value.client.return_value = mock_client
        mock_client.get_function.return_value = {
            "Code": {"Location": "https://example.com/code.zip"}
        }

        copier = LambdaCopier()
        result = copier.get_function_code_url("test-function")

        assert result == "https://example.com/code.zip"
        mock_client.get_function.assert_called_once_with(FunctionName="test-function")

    @patch("requests.get")
    def test_download_function_code_success(self, mock_get: MagicMock) -> None:
        """Test successful function code download."""
        # Setup mocks
        mock_response = MagicMock()
        mock_response.content = b"test-zip-content"
        mock_get.return_value = mock_response

        copier = LambdaCopier()
        result = copier.download_function_code("https://example.com/code.zip")

        assert result == b"test-zip-content"
        mock_get.assert_called_once_with("https://example.com/code.zip", timeout=300)
        mock_response.raise_for_status.assert_called_once()

    @patch("boto3.Session")
    def test_get_function_tags_success(self, mock_session: MagicMock) -> None:
        """Test successful function tags retrieval."""
        # Setup mocks
        mock_client = MagicMock()
        mock_session.return_value.client.return_value = mock_client
        mock_client.list_tags.return_value = {"Tags": {"Environment": "prod", "Team": "backend"}}

        copier = LambdaCopier()
        result = copier.get_function_tags("arn:aws:lambda:us-east-1:123456789012:function:test")

        assert result == {"Environment": "prod", "Team": "backend"}
        mock_client.list_tags.assert_called_once_with(
            Resource="arn:aws:lambda:us-east-1:123456789012:function:test"
        )

    @patch("boto3.Session")
    def test_get_event_source_mappings_success(self, mock_session: MagicMock) -> None:
        """Test successful event source mappings retrieval."""
        # Setup mocks
        mock_client = MagicMock()
        mock_session.return_value.client.return_value = mock_client
        mock_client.list_event_source_mappings.return_value = {
            "EventSourceMappings": [
                {
                    "UUID": "test-uuid",
                    "EventSourceArn": "arn:aws:sqs:us-east-1:123456789012:test-queue",
                    "BatchSize": 10,
                }
            ]
        }

        copier = LambdaCopier()
        result = copier.get_event_source_mappings("test-function")

        assert len(result) == 1
        assert result[0]["UUID"] == "test-uuid"
        mock_client.list_event_source_mappings.assert_called_once_with(FunctionName="test-function")


class TestSetupLogging:
    """Test cases for setup_logging function."""

    def test_setup_logging_default(self) -> None:
        """Test setup_logging with default parameters."""
        setup_logging()
        # Check that logging is configured at INFO level by testing effective level
        logger = logging.getLogger(__name__)
        assert logger.getEffectiveLevel() <= logging.INFO

    def test_setup_logging_verbose(self) -> None:
        """Test setup_logging with verbose enabled."""
        setup_logging(verbose=True)
        # Check that logging is configured at DEBUG level by testing effective level
        logger = logging.getLogger(__name__)
        assert logger.getEffectiveLevel() <= logging.DEBUG


def test_lambda_copier_integration() -> None:
    """Example of using the LambdaCopier class programmatically."""
    # This is more of an integration test that would require real AWS credentials
    # For unit testing, we use mocks above

    # Setup logging
    setup_logging(verbose=True)
    logger = logging.getLogger(__name__)

    # Initialize the copier with the developers profile
    copier = LambdaCopier(region="us-east-1", profile="developers-265558500464")

    # This test just checks that the copier can be initialized
    assert copier.region == "us-east-1"
    assert copier.profile == "developers-265558500464"
    logger.info("LambdaCopier initialized successfully with developers profile")


def test_individual_methods_integration() -> None:
    """Example of using individual methods of the LambdaCopier class."""
    setup_logging(verbose=True)
    logger = logging.getLogger(__name__)

    copier = LambdaCopier(region="us-east-1", profile="developers-265558500464")

    # This test just checks that the copier can be initialized with methods available
    assert hasattr(copier, "get_function_configuration")
    assert hasattr(copier, "get_function_code_url")
    assert hasattr(copier, "download_function_code")
    assert hasattr(copier, "get_function_tags")
    assert hasattr(copier, "get_event_source_mappings")

    logger.info("All LambdaCopier methods are available with developers profile")


if __name__ == "__main__":
    pytest.main([__file__])
