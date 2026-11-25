import importlib
import json
from pathlib import Path

import pytest
from fastapi.routing import APIRoute


ROUTERS = json.loads(Path(__file__).with_name("routes.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("module,expected_routes", ROUTERS.items(), ids=ROUTERS)
def test_router_contract(api, module, expected_routes):
    schema = api.openapi()
    registered = {
        (method, path)
        for path, operations in schema["paths"].items()
        for method in operations
        if method in {"get", "post", "put", "patch", "delete", "head", "options", "trace"}
    }
    router = importlib.import_module(module).router
    actual_routes = {
        (method, route.path)
        for route in router.routes if isinstance(route, APIRoute)
        for method in route.methods
    }
    expected = {tuple(route) for route in expected_routes}

    assert actual_routes == expected
    assert {(method.lower(), path) for method, path in expected} <= registered


def test_every_router_has_a_contract():
    router_root = Path(__file__).resolve().parents[1] / "app" / "routers"
    modules = {
        "app.routers." + ".".join(path.relative_to(router_root).with_suffix("").parts)
        for path in router_root.rglob("*.py") if path.name != "__init__.py"
    }
    assert modules == ROUTERS.keys()
