#!/bin/bash

# Example usage script for the Lambda copier utility
# This demonstrates how to use the Python utility from bash

# Example 1: Basic copy (equivalent to your original bash script)
echo "Example 1: Basic function copy"
echo "python lambda_copier.py getPlayerStats getPlayerStatsSpecificVersionName"
echo ""

# Example 2: Copy with specific region
echo "Example 2: Copy with different region"
echo "python lambda_copier.py getPlayerStats getPlayerStatsV2 --region us-west-2"
echo ""

# Example 3: Copy without event sources
echo "Example 3: Copy without event source mappings"
echo "python lambda_copier.py getPlayerStats getPlayerStatsV2 --no-event-sources"
echo ""

# Example 4: Copy with verbose logging
echo "Example 4: Copy with verbose logging"
echo "python lambda_copier.py getPlayerStats getPlayerStatsV2 --verbose"
echo ""

# Example 5: Copy using AWS profile
echo "Example 5: Copy using specific AWS profile"
echo "python lambda_copier.py getPlayerStats getPlayerStatsV2 --profile production"
echo ""

# To actually run one of these, uncomment the line below and modify as needed:
# python lambda_copier.py getPlayerStats getPlayerStatsSpecificVersionName --verbose