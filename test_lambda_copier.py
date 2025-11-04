#!/usr/bin/env python3
"""
Test script for the Lambda copier utility.
This script demonstrates how to use the LambdaCopier class programmatically.
"""

import logging
from lambda_copier import LambdaCopier, setup_logging


def test_lambda_copier():
    """
    Example of using the LambdaCopier class programmatically.
    """
    # Setup logging
    setup_logging(verbose=True)
    logger = logging.getLogger(__name__)

    # Initialize the copier
    copier = LambdaCopier(region="us-east-1")

    # Example function names (replace with actual function names)
    source_function = "your-source-function"
    dest_function = "your-dest-function"

    try:
        # Copy the function
        dest_arn = copier.copy_function(
            source_function=source_function,
            dest_function=dest_function,
            copy_event_sources=True,
        )

        logger.info("Successfully copied function!")
        logger.info(f"New function ARN: {dest_arn}")

    except Exception as e:
        logger.error(f"Failed to copy function: {e}")


def test_individual_methods():
    """
    Example of using individual methods of the LambdaCopier class.
    """
    setup_logging(verbose=True)
    logger = logging.getLogger(__name__)

    copier = LambdaCopier(region="us-east-1")

    # Example function name (replace with actual function name)
    function_name = "your-function-name"

    try:
        # Get function configuration
        config = copier.get_function_configuration(function_name)
        logger.info(f"Function runtime: {config['Runtime']}")
        logger.info(f"Function handler: {config['Handler']}")
        logger.info(f"Function memory: {config['MemorySize']} MB")
        logger.info(f"Function timeout: {config['Timeout']} seconds")

        # Get function tags
        tags = copier.get_function_tags(config["FunctionArn"])
        logger.info(f"Function has {len(tags)} tags")

        # Get event source mappings
        mappings = copier.get_event_source_mappings(function_name)
        logger.info(f"Function has {len(mappings)} event source mappings")

    except Exception as e:
        logger.error(f"Error: {e}")


if __name__ == "__main__":
    print("This is a test script. Uncomment the function calls below to test.")
    print("Make sure to replace the example function names with real ones.")

    # Uncomment to test (make sure to use real function names):
    # test_individual_methods()
    # test_lambda_copier()
