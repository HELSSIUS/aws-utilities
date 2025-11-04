#!/usr/bin/env python3
"""
AWS Lambda Function Copier

This utility copies an AWS Lambda function with all its configurations,
including code, environment variables, VPC settings, layers, tags, and event sources.

Usage:
    python lambda_copier.py <source_function> <destination_function> [options]

Example:
    python lambda_copier.py getPlayerStats getPlayerStatsSpecificVersionName --region us-east-1
"""

import argparse
import logging
import sys
from typing import Dict, Any, Optional, List
import boto3
from botocore.exceptions import ClientError, NoCredentialsError
import requests


class LambdaCopier:
    """AWS Lambda function copier utility."""

    def __init__(self, region: str = "us-east-1", profile: Optional[str] = None):
        """
        Initialize the Lambda copier.

        Args:
            region: AWS region to operate in
            profile: AWS profile to use (optional)
        """
        self.region = region
        self.profile = profile

        # Initialize AWS session and clients
        session = boto3.Session(profile_name=profile) if profile else boto3.Session()
        self.lambda_client = session.client("lambda", region_name=region)

        # Configure logging
        self.logger = logging.getLogger(__name__)

    def get_function_configuration(self, function_name: str) -> Dict[str, Any]:
        """
        Get the complete configuration of a Lambda function.

        Args:
            function_name: Name of the source function

        Returns:
            Dictionary containing function configuration

        Raises:
            ClientError: If function doesn't exist or access denied
        """
        try:
            response = self.lambda_client.get_function_configuration(
                FunctionName=function_name
            )
            self.logger.info(f"Retrieved configuration for function: {function_name}")
            return response
        except ClientError as e:
            self.logger.error(f"Failed to get configuration for {function_name}: {e}")
            raise

    def get_function_code_url(self, function_name: str) -> str:
        """
        Get the download URL for the function's code.

        Args:
            function_name: Name of the source function

        Returns:
            URL to download the function code

        Raises:
            ClientError: If function doesn't exist or access denied
        """
        try:
            response = self.lambda_client.get_function(FunctionName=function_name)
            code_location = response["Code"]["Location"]
            self.logger.info(f"Retrieved code URL for function: {function_name}")
            return code_location
        except ClientError as e:
            self.logger.error(f"Failed to get code URL for {function_name}: {e}")
            raise

    def download_function_code(self, code_url: str) -> bytes:
        """
        Download the function code from the provided URL.

        Args:
            code_url: URL to download the code from

        Returns:
            Function code as bytes

        Raises:
            requests.RequestException: If download fails
        """
        try:
            self.logger.info("Downloading function code...")
            response = requests.get(code_url, timeout=300)
            response.raise_for_status()
            self.logger.info(
                f"Downloaded {len(response.content)} bytes of function code"
            )
            return response.content
        except requests.RequestException as e:
            self.logger.error(f"Failed to download function code: {e}")
            raise

    def get_function_tags(self, function_arn: str) -> Dict[str, str]:
        """
        Get all tags for a Lambda function.

        Args:
            function_arn: ARN of the function

        Returns:
            Dictionary of tags
        """
        try:
            response = self.lambda_client.list_tags(Resource=function_arn)
            tags = response.get("Tags", {})
            self.logger.info(f"Retrieved {len(tags)} tags for function")
            return tags
        except ClientError as e:
            self.logger.warning(f"Failed to get tags: {e}")
            return {}

    def get_event_source_mappings(self, function_name: str) -> List[Dict[str, Any]]:
        """
        Get all event source mappings for a function.

        Args:
            function_name: Name of the source function

        Returns:
            List of event source mapping configurations
        """
        try:
            response = self.lambda_client.list_event_source_mappings(
                FunctionName=function_name
            )
            mappings = response.get("EventSourceMappings", [])
            self.logger.info(f"Found {len(mappings)} event source mappings")
            return mappings
        except ClientError as e:
            self.logger.warning(f"Failed to get event source mappings: {e}")
            return []

    def create_function(
        self,
        source_config: Dict[str, Any],
        dest_function_name: str,
        function_code: bytes,
    ) -> str:
        """
        Create a new Lambda function with the provided configuration and code.

        Args:
            source_config: Configuration from source function
            dest_function_name: Name for the new function
            function_code: Function code as bytes

        Returns:
            ARN of the created function

        Raises:
            ClientError: If function creation fails
        """
        # Prepare create function parameters
        create_params = {
            "FunctionName": dest_function_name,
            "Role": source_config["Role"],
            "Code": {"ZipFile": function_code},
            "Runtime": source_config["Runtime"],
            "Handler": source_config["Handler"],
            "Description": source_config.get("Description", ""),
            "Timeout": source_config["Timeout"],
            "MemorySize": source_config["MemorySize"],
            "Architectures": source_config.get("Architectures", ["x86_64"]),
            "PackageType": source_config.get("PackageType", "Zip"),
        }

        # Add environment variables if they exist
        if "Environment" in source_config and source_config["Environment"].get(
            "Variables"
        ):
            create_params["Environment"] = {
                "Variables": source_config["Environment"]["Variables"]
            }

        # Add VPC configuration if it exists
        if (
            "VpcConfig" in source_config
            and source_config["VpcConfig"].get("VpcId")
            and source_config["VpcConfig"].get("VpcId") != ""
        ):
            create_params["VpcConfig"] = {
                "SubnetIds": source_config["VpcConfig"]["SubnetIds"],
                "SecurityGroupIds": source_config["VpcConfig"]["SecurityGroupIds"],
            }

        # Add layers if they exist
        if "Layers" in source_config and source_config["Layers"]:
            create_params["Layers"] = [
                layer["Arn"] for layer in source_config["Layers"]
            ]

        # Add dead letter config if it exists
        if "DeadLetterConfig" in source_config and source_config[
            "DeadLetterConfig"
        ].get("TargetArn"):
            create_params["DeadLetterConfig"] = source_config["DeadLetterConfig"]

        # Add KMS key if it exists
        if "KMSKeyArn" in source_config:
            create_params["KMSKeyArn"] = source_config["KMSKeyArn"]

        # Add tracing config if it exists
        if "TracingConfig" in source_config:
            create_params["TracingConfig"] = source_config["TracingConfig"]

        # Add reserved concurrency if it exists
        if "ReservedConcurrencyExecutions" in source_config:
            # Note: ReservedConcurrencyExecutions is set separately after function creation
            pass

        try:
            self.logger.info(f"Creating function: {dest_function_name}")
            response = self.lambda_client.create_function(**create_params)
            function_arn = response["FunctionArn"]
            self.logger.info(f"Successfully created function: {dest_function_name}")

            # Set reserved concurrency if it was configured
            if "ReservedConcurrencyExecutions" in source_config:
                try:
                    self.lambda_client.put_reserved_concurrency_policy(
                        FunctionName=dest_function_name,
                        ReservedConcurrencyExecutions=source_config[
                            "ReservedConcurrencyExecutions"
                        ],
                    )
                    self.logger.info("Set reserved concurrency")
                except ClientError as e:
                    self.logger.warning(f"Failed to set reserved concurrency: {e}")

            return function_arn

        except ClientError as e:
            self.logger.error(f"Failed to create function {dest_function_name}: {e}")
            raise

    def copy_tags(self, source_tags: Dict[str, str], dest_function_arn: str) -> None:
        """
        Copy tags to the destination function.

        Args:
            source_tags: Tags from source function
            dest_function_arn: ARN of destination function
        """
        if not source_tags:
            self.logger.info("No tags to copy")
            return

        try:
            self.lambda_client.tag_resource(
                Resource=dest_function_arn, Tags=source_tags
            )
            self.logger.info(f"Successfully copied {len(source_tags)} tags")
        except ClientError as e:
            self.logger.warning(f"Failed to copy tags: {e}")

    def copy_event_source_mappings(
        self, mappings: List[Dict[str, Any]], dest_function_name: str
    ) -> None:
        """
        Copy event source mappings to the destination function.

        Args:
            mappings: List of event source mappings from source function
            dest_function_name: Name of destination function
        """
        if not mappings:
            self.logger.info("No event source mappings to copy")
            return

        for mapping in mappings:
            try:
                create_params = {
                    "EventSourceArn": mapping["EventSourceArn"],
                    "FunctionName": dest_function_name,
                    "BatchSize": mapping.get("BatchSize", 10),
                }

                # Add optional parameters if they exist
                optional_params = [
                    "StartingPosition",
                    "ParallelizationFactor",
                    "MaximumBatchingWindowInSeconds",
                    "DestinationConfig",
                    "MaximumRecordAgeInSeconds",
                    "BisectBatchOnFunctionError",
                    "MaximumRetryAttempts",
                    "FilterCriteria",
                    "SourceAccessConfigurations",
                ]

                for param in optional_params:
                    if param in mapping:
                        create_params[param] = mapping[param]

                response = self.lambda_client.create_event_source_mapping(
                    **create_params
                )
                self.logger.info(f"Created event source mapping: {response['UUID']}")

            except ClientError as e:
                self.logger.warning(f"Failed to create event source mapping: {e}")

    def copy_function(
        self, source_function: str, dest_function: str, copy_event_sources: bool = True
    ) -> str:
        """
        Copy a Lambda function with all its configurations.

        Args:
            source_function: Name of the source function
            dest_function: Name of the destination function
            copy_event_sources: Whether to copy event source mappings

        Returns:
            ARN of the created function

        Raises:
            Exception: If any step of the copying process fails
        """
        try:
            # Step 1: Get source function configuration
            self.logger.info(f"Starting copy from {source_function} to {dest_function}")
            source_config = self.get_function_configuration(source_function)

            # Step 2: Get function code
            code_url = self.get_function_code_url(source_function)
            function_code = self.download_function_code(code_url)

            # Step 3: Get tags
            source_arn = source_config["FunctionArn"]
            tags = self.get_function_tags(source_arn)

            # Step 4: Get event source mappings
            event_mappings = []
            if copy_event_sources:
                event_mappings = self.get_event_source_mappings(source_function)

            # Step 5: Create the new function
            dest_arn = self.create_function(source_config, dest_function, function_code)

            # Step 6: Copy tags
            self.copy_tags(tags, dest_arn)

            # Step 7: Copy event source mappings
            if copy_event_sources:
                self.copy_event_source_mappings(event_mappings, dest_function)

            self.logger.info(
                f"Successfully copied {source_function} to {dest_function}"
            )
            return dest_arn

        except Exception as e:
            self.logger.error(f"Failed to copy function: {e}")
            raise


def setup_logging(verbose: bool = False) -> None:
    """Configure logging for the application."""
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )


def main():
    """Main entry point for the Lambda copier utility."""
    parser = argparse.ArgumentParser(
        description="Copy AWS Lambda functions with all configurations",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Basic copy
  python lambda_copier.py getPlayerStats getPlayerStatsV2
  
  # Copy with specific region and profile
  python lambda_copier.py getPlayerStats getPlayerStatsV2 --region us-west-2 --profile prod
  
  # Copy without event source mappings
  python lambda_copier.py getPlayerStats getPlayerStatsV2 --no-event-sources
  
  # Verbose logging
  python lambda_copier.py getPlayerStats getPlayerStatsV2 --verbose
        """,
    )

    parser.add_argument(
        "source_function", help="Name of the source Lambda function to copy"
    )
    parser.add_argument(
        "dest_function", help="Name for the destination Lambda function"
    )
    parser.add_argument(
        "--region", default="us-east-1", help="AWS region (default: us-east-1)"
    )
    parser.add_argument("--profile", help="AWS profile to use (optional)")
    parser.add_argument(
        "--no-event-sources",
        action="store_true",
        help="Skip copying event source mappings",
    )
    parser.add_argument(
        "--verbose", "-v", action="store_true", help="Enable verbose logging"
    )

    args = parser.parse_args()

    # Setup logging
    setup_logging(args.verbose)
    logger = logging.getLogger(__name__)

    try:
        # Validate AWS credentials
        try:
            session = (
                boto3.Session(profile_name=args.profile)
                if args.profile
                else boto3.Session()
            )
            sts = session.client("sts")
            identity = sts.get_caller_identity()
            logger.info(f"Using AWS account: {identity['Account']}")
        except NoCredentialsError:
            logger.error(
                "AWS credentials not found. Please configure your credentials."
            )
            sys.exit(1)
        except ClientError as e:
            logger.error(f"AWS credentials error: {e}")
            sys.exit(1)

        # Initialize copier and perform copy
        copier = LambdaCopier(region=args.region, profile=args.profile)

        # Check if destination function already exists
        try:
            copier.get_function_configuration(args.dest_function)
            logger.error(f"Destination function '{args.dest_function}' already exists")
            sys.exit(1)
        except ClientError as e:
            if e.response["Error"]["Code"] != "ResourceNotFoundException":
                logger.error(f"Error checking destination function: {e}")
                sys.exit(1)

        # Perform the copy
        dest_arn = copier.copy_function(
            args.source_function,
            args.dest_function,
            copy_event_sources=not args.no_event_sources,
        )

        logger.info(
            f"Successfully cloned {args.source_function} -> {args.dest_function}"
        )
        logger.info(f"Destination function ARN: {dest_arn}")

    except KeyboardInterrupt:
        logger.info("Operation cancelled by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
