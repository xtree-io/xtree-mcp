"""MCP tool registry tests."""

import ast
import inspect
from pathlib import Path

from xtree_mcp import api
from xtree_mcp.registry import MCP_TOOLS

_SERVER = ast.parse(Path(api.__file__).with_name("server.py").read_text(encoding="utf-8"))


def test_server_tools_call_api_with_known_args():
    bad = []
    for node in ast.walk(_SERVER):
        if not (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and isinstance(node.func.value, ast.Name)
            and node.func.value.id == "api"
        ):
            continue
        params = inspect.signature(getattr(api, node.func.attr)).parameters
        bad += [f"{node.func.attr}({kw.arg}=)" for kw in node.keywords if kw.arg not in params]
    assert bad == []


def test_registry_matches_server_tools():
    tools = {
        node.name
        for node in _SERVER.body
        if isinstance(node, ast.FunctionDef)
        and any(ast.unparse(d) == "mcp.tool()" for d in node.decorator_list)
    }
    assert tools == {name for name, _ in MCP_TOOLS}


def test_mcp_tool_count():
    assert len(MCP_TOOLS) == 10


def test_mcp_tool_names_unique():
    names = [name for name, _ in MCP_TOOLS]
    assert len(names) == len(set(names))


def test_mcp_omits_unlisted_tools():
    slugs = {s for _, s in MCP_TOOLS}
    assert "wechat.accounts.search-by-owner-live" not in slugs
    assert not any(s.startswith("wechat.library.") for s in slugs)
