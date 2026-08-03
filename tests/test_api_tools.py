import json

from src.agent.coordinator_agent import extract_api_name_from_response
from src.tools.api_tools import call_api, get_api_list, select_api


def test_api_catalog_contains_26_specs():
    api_list = get_api_list()

    assert len(api_list) == 26
    assert {api["api_name"] for api in api_list} >= {
        "track",
        "createOrder",
        "searchChannelPrice",
    }


def test_select_api_loads_full_specification():
    result = select_api("track")

    assert result["status"] == "success"
    assert result["api_spec"]["api_name"] == "track"


def test_select_api_reports_available_names():
    result = select_api("missing-api")

    assert result["error"] == "API 'missing-api' not found"
    assert "track" in result["available_apis"]


def test_call_api_uses_local_mock_adapter():
    result = json.loads(
        call_api("track", {"datas": {"customernumber": ["TEST001"]}})
    )

    assert result["code"] == 0
    assert result["data"][0]["searchNumber"] == "TEST001"


def test_extract_api_name_uses_catalog_names():
    assert extract_api_name_from_response("Use searchChannelPrice for this request") == "searchChannelPrice"
    assert extract_api_name_from_response("No matching operation") is None
