"""Run the tools against the real AgentPhone SDK, faking only the HTTP API."""

import asyncio
import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest
from agentphone import AgentPhone
from agents.tool_context import ToolContext

from openai_agents_agentphone import tools

CALL = {
    "id": "call_1",
    "fromNumber": "+14155550001",
    "toNumber": "+14155550002",
    "direction": "outbound",
    "status": "completed",
    "startedAt": "2026-01-01T00:00:00Z",
}
AGENT = {"id": "agt_1", "name": "Support", "createdAt": "2026-01-01T00:00:00Z"}


@pytest.fixture
def api():
    """A local stand-in for the AgentPhone API, so the real SDK is exercised."""
    requests = []

    class Handler(BaseHTTPRequestHandler):
        def _reply(self):
            raw = self.rfile.read(int(self.headers.get("Content-Length") or 0))
            path = self.path.split("?")[0]
            requests.append((self.command, path, json.loads(raw) if raw else None))
            item = CALL if path == "/v1/calls" else AGENT
            if self.command == "GET":
                item = {"data": [item], "total": 1, "hasMore": False}
            body = json.dumps(item).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        do_GET = do_POST = _reply

        def log_message(self, *args):
            pass

    server = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_port}", requests
    server.shutdown()
    server.server_close()


@pytest.fixture
def run(api, monkeypatch):
    monkeypatch.setattr(tools, "_client", AgentPhone(api_key="test", base_url=api[0]))

    def _run(name, /, **kwargs):
        tool = tools.ALL_TOOLS[name]
        arguments = json.dumps(kwargs)
        context = ToolContext(
            context=None,
            tool_name=tool.name,
            tool_call_id="1",
            tool_arguments=arguments,
        )
        return asyncio.run(tool.on_invoke_tool(context, arguments))

    return _run


def test_make_call_places_the_call(run, api):
    result = run(
        "make_call",
        agent_id="agt_1",
        to_number="+14155550002",
        topic="Confirm the appointment",
        initial_greeting="Hi!",
    )

    assert json.loads(result)["id"] == "call_1"
    [(method, path, body)] = api[1]
    assert (method, path) == ("POST", "/v1/calls")
    assert body["agentId"] == "agt_1"
    assert body["toNumber"] == "+14155550002"
    assert body["systemPrompt"] == "Confirm the appointment"
    assert body["initialGreeting"] == "Hi!"


def test_create_agent_sends_prompt_and_voice_mode(run, api):
    result = run(
        "create_agent", name="Support", system_prompt="Be kind.", voice_mode="hosted"
    )

    assert json.loads(result)["id"] == "agt_1"
    [(method, path, body)] = api[1]
    assert (method, path) == ("POST", "/v1/agents")
    assert body["systemPrompt"] == "Be kind."
    assert body["voiceMode"] == "hosted"


@pytest.mark.parametrize(
    "tool, item_id", [("list_calls", "call_1"), ("list_agents", "agt_1")]
)
def test_list_results_are_json_objects(run, tool, item_id):
    assert json.loads(run(tool))["data"][0]["id"] == item_id
