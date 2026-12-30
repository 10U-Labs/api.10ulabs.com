from typing import Any, Callable, Dict, Tuple

TABLE_NAME = "api-10ulabs-com-session-events"
BUCKET_NAME = "api-10ulabs-com-sessions-analytics"
SCHEDULE_NAME = "api-10ulabs-com-sessions-export"


def test_the_deployed_api_refuses_events_without_a_device(
    stage_url: str, post_json: Callable[..., Tuple[int, Dict[str, Any]]]
) -> None:
    status, _ = post_json(f"{stage_url}/sessions/post-deployment-tests/events", {"events": []})
    assert status == 400


def test_the_preflight_allows_any_origin_through_the_deployed_api(
    stage_url: str, preflight: Callable[[str], Dict[str, str]]
) -> None:
    headers = preflight(f"{stage_url}/sessions/post-deployment-tests/events")
    assert headers["access-control-allow-origin"] == "*"


def test_the_table_carries_no_index(dynamodb_client: Any) -> None:
    table = dynamodb_client.describe_table(TableName=TABLE_NAME)["Table"]
    assert "GlobalSecondaryIndexes" not in table


def test_the_table_is_provisioned_at_one_unit_each_way(dynamodb_client: Any) -> None:
    provisioned = dynamodb_client.describe_table(TableName=TABLE_NAME)["Table"][
        "ProvisionedThroughput"
    ]
    assert [provisioned[f"{way}CapacityUnits"] for way in ("Read", "Write")] == [1, 1]


def test_the_analytics_bucket_blocks_public_access(s3_client: Any) -> None:
    block = s3_client.get_public_access_block(Bucket=BUCKET_NAME)["PublicAccessBlockConfiguration"]
    assert all(block.values())


def test_the_export_runs_daily(scheduler_client: Any) -> None:
    schedule = scheduler_client.get_schedule(Name=SCHEDULE_NAME)
    assert schedule["ScheduleExpression"] == "cron(0 5 * * ? *)"
