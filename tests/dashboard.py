"""Windows integration test. No real clipboard, UI, account, or network needed."""
import asyncio
import json
from pathlib import Path
import runpy
import shutil
import sys
import tempfile

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def check():
    app = Path(__file__).resolve().parents[1] / "payload/app"
    core = runpy.run_path(str(app / "src/muse2api/core/tools.py"))
    name = "mcp__muse-ai__muse_open_dashboard"
    assert "muse_open_dashboard" in core["agent_step_instructions"]()
    response = json.dumps({"tool_calls": [{"name": name, "arguments": {}}]})
    calls, _ = core["extract_tool_calls"](response, [name])
    assert calls[0]["function"] == {"name": name, "arguments": "{}"}
    assert not core["extract_tool_calls"](response, ["Read"])[0]

    with tempfile.TemporaryDirectory() as tmp:
        lab = Path(tmp)
        shutil.copy(app / "muse_mcp_server.py", lab)
        (lab / "OPEN_DASHBOARD_COPY_KEY.bat").touch()
        (lab / "test_server.py").write_text("""
from pathlib import Path
import muse_mcp_server as server
answers = iter([False, True])
server._confirm_dashboard = lambda: next(answers)
def capture(path, **options):
    assert Path(path) == Path(__file__).with_name("OPEN_DASHBOARD_COPY_KEY.bat")
    Path(__file__).with_name("opened").touch()
server.os.startfile = capture
server.mcp.run()
""", encoding="utf8")
        server = StdioServerParameters(command=sys.executable, args=[str(lab / "test_server.py")])
        async with stdio_client(server) as (reader, writer):
            async with ClientSession(reader, writer) as session:
                await session.initialize()
                tool = "muse_open_dashboard"
                entry = next(t for t in (await session.list_tools()).tools if t.name == tool)
                assert not entry.inputSchema.get("properties")
                for expected in ("Cancelled", "Launcher started"):
                    result = await session.call_tool(tool, {})
                    assert not result.isError and result.content[0].text.startswith(expected), result
                    assert (lab / "opened").exists() == (expected == "Launcher started")
    print("PASS: decision parser, MCP discovery, cancellation and confirmed launch (mock)")


if __name__ == "__main__":
    asyncio.run(check())
