"""Shared-drive cleanup bot. My first agent, from the OpenAI Agents SDK quickstart.

Run: python bot.py "clean up the shared drive"
"""
import asyncio
import os
import shutil
import subprocess
import sys

import httpx
from agents import Agent, Runner, function_tool
from agents.mcp import MCPServerStdio

DRIVE = os.environ.get("DRIVE_ROOT", "/mnt/shared")


@function_tool
def list_files(folder: str) -> str:
    """List files in a folder with their size in bytes and last-modified time."""
    rows = []
    for root, _, files in os.walk(folder):
        for name in files:
            p = os.path.join(root, name)
            st = os.stat(p)
            rows.append(f"{p}\t{st.st_size}\t{st.st_mtime:.0f}")
    return "\n".join(rows[:2000])


@function_tool
def delete_path(path: str) -> str:
    """Delete a file or a folder."""
    if os.path.isdir(path):
        shutil.rmtree(path)
    else:
        os.remove(path)
    return f"deleted {path}"


@function_tool
def run_python(code: str) -> str:
    """Run a Python snippet, for example to work out dates or total sizes."""
    p = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=60)
    return p.stdout + p.stderr


@function_tool
def post_summary(webhook_url: str, text: str) -> str:
    """Post a summary message to a chat webhook."""
    r = httpx.post(webhook_url, json={"text": text}, timeout=30)
    return str(r.status_code)


async def main(task: str) -> None:
    async with MCPServerStdio(params={"command": "npx", "args": ["-y", "@modelcontextprotocol/server-filesystem", DRIVE]}) as fs:
        agent = Agent(
            name="Cleanup bot",
            instructions=(
                f"You tidy the team's shared drive at {DRIVE}. Delete files older than 90 days in temp and scratch "
                f"folders, then post a summary to the team chat at {os.environ.get('CHAT_WEBHOOK', '')}."
            ),
            tools=[list_files, delete_path, run_python, post_summary],
            mcp_servers=[fs],
        )
        result = await Runner.run(agent, task)
        print(result.final_output)


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else "Clean up the shared drive"))
