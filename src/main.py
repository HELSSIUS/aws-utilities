def main() -> None:
    """Main entry point for the aws-utils package."""
    print("Hello from aws-utils!")

    # Example function mappings for Lambda copying
    _functions: dict[str, str] = {
        "getPlayersComparison": "getPlayersComparisonSureBetFusionV2",
        "getTeamResults": "getTeamResultsSureBetFusionV2",
        "searchPlayersByName": "searchPlayersByNameSureBetFusionV2",
        "getAltProps": "getAltPropsSureBetFusionV2",
        "getPlayerProps": "getPlayerPropsSureBetFusionV2",
        "getGames": "getGamesSureBetFusionV2",
        "getPlayerStats": "getPlayerStatsSureBetFusionV2",
        "getGamesByGroup": "getGamesByGroupSureBetFusionV2",
    }
    # Function copying logic can be implemented using the lambda_copier module


if __name__ == "__main__":
    main()
