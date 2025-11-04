# AWS Lambda Function Copier

A robust Python utility to copy AWS Lambda functions with all their configurations, including code, environment variables, VPC settings, layers, tags, and event source mappings.

## Features

- **Complete Function Copy**: Copies all function configurations including:
  - Runtime, handler, timeout, memory settings
  - Environment variables
  - VPC configuration (subnets, security groups)
  - Layers
  - Dead letter queues
  - KMS encryption settings
  - Tracing configuration
  - Reserved concurrency

- **Code Transfer**: Downloads source function code and uploads to destination
- **Tags Preservation**: Copies all tags from source to destination function
- **Event Source Mappings**: Optionally copies event triggers (SQS, DynamoDB, etc.)
- **Error Handling**: Comprehensive error handling with detailed logging
- **AWS Profile Support**: Works with AWS profiles and different regions
- **Validation**: Prevents overwriting existing functions

## Installation

1. Clone or download the utility:
```bash
git clone <repository-url>
cd aws-utils
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Ensure you have AWS credentials configured:
```bash
aws configure
# or use AWS profiles, environment variables, or IAM roles
```

## Usage

### Basic Usage

```bash
python lambda_copier.py <source_function> <destination_function>
```

### Examples

```bash
# Basic copy
python lambda_copier.py getPlayerStats getPlayerStatsV2

# Copy with specific region and AWS profile
python lambda_copier.py getPlayerStats getPlayerStatsV2 --region us-west-2 --profile developers-265558500464

# Copy without event source mappings
python lambda_copier.py getPlayerStats getPlayerStatsV2 --no-event-sources

# Enable verbose logging
python lambda_copier.py getPlayerStats getPlayerStatsV2 --verbose

# Copy with developers profile (recommended)
python lambda_copier.py getPlayerStats getPlayerStatsV2 --profile developers-265558500464
```

### Command Line Options

- `source_function`: Name of the source Lambda function to copy (required)
- `dest_function`: Name for the destination Lambda function (required)
- `--region`: AWS region (default: us-east-1)
- `--profile`: AWS profile to use (optional)
- `--no-event-sources`: Skip copying event source mappings
- `--verbose`, `-v`: Enable verbose logging

### Help

```bash
python lambda_copier.py --help
```

## Required AWS Permissions

The utility requires the following AWS IAM permissions:

```json
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Action": [
                "lambda:GetFunction",
                "lambda:GetFunctionConfiguration",
                "lambda:CreateFunction",
                "lambda:ListTags",
                "lambda:TagResource",
                "lambda:ListEventSourceMappings",
                "lambda:GetEventSourceMapping",
                "lambda:CreateEventSourceMapping",
                "lambda:PutReservedConcurrencyPolicy"
            ],
            "Resource": "*"
        },
        {
            "Effect": "Allow",
            "Action": [
                "iam:PassRole"
            ],
            "Resource": "arn:aws:iam::*:role/*"
        }
    ]
}
```

## How It Works

1. **Retrieves Source Configuration**: Fetches complete configuration of the source Lambda function
2. **Downloads Code**: Downloads the function's deployment package
3. **Gets Tags**: Retrieves all tags associated with the source function
4. **Gets Event Mappings**: Optionally retrieves event source mappings (triggers)
5. **Creates Destination**: Creates new function with identical configuration
6. **Copies Tags**: Applies all tags to the new function
7. **Copies Event Sources**: Recreates event source mappings for the new function

## Limitations

- The utility requires the source function's execution role to exist and be accessible
- Some event source mappings may require additional permissions to recreate
- Reserved concurrency settings are copied but may require additional permissions
- Function aliases and versions are not copied (only $LATEST)

## Error Handling

The utility includes comprehensive error handling:

- **Credential Validation**: Checks AWS credentials before starting
- **Function Existence**: Validates source function exists and destination doesn't
- **Permission Errors**: Clear error messages for insufficient permissions
- **Network Issues**: Handles timeouts and network errors during code download
- **Partial Failures**: Continues operation even if some optional features fail (tags, event sources)

## Logging

The utility provides detailed logging:

- **INFO level**: Progress updates and successful operations
- **WARNING level**: Non-critical failures (e.g., failed to copy tags)
- **ERROR level**: Critical failures that stop the operation
- **DEBUG level**: Detailed information (use `--verbose` flag)

## Comparison with Bash Script

This Python utility improves upon the provided bash script by:

1. **Better Error Handling**: Comprehensive exception handling vs basic error checking
2. **Type Safety**: Static typing and validation vs string manipulation
3. **Maintainability**: Object-oriented design vs procedural scripting
4. **Features**: More complete configuration copying (reserved concurrency, tracing, etc.)
5. **Logging**: Structured logging vs echo statements
6. **Validation**: Prevents common mistakes like overwriting existing functions
7. **Cross-platform**: Works on Windows, macOS, and Linux vs bash-only

## Contributing

To contribute to this utility:

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For issues and questions:

1. Check the logs for detailed error messages
2. Verify AWS permissions and credentials
3. Ensure source function exists and is accessible
4. Check AWS service limits and quotas

## Changelog

### v1.0.0
- Initial release with complete Lambda function copying
- Support for all major Lambda configurations
- Event source mapping support
- Comprehensive error handling and logging