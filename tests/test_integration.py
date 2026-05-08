from fastapi.routing import APIRoute

from src.main import app


def test_api_exposes_exactly_five_business_endpoints():
    paths = sorted(route.path for route in app.routes if isinstance(route, APIRoute))
    assert paths == [
        "/eval/latest",
        "/eval/rerun-failed",
        "/prompt-review",
        "/query/stream",
        "/trace/{job_id}",
    ]

