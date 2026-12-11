"""Website checker agent. Built by following the LangChain quickstart.

Run: python agent.py "check https://example-shop.test and email me a report"
"""
import os
import smtplib
import subprocess
import sys
from email.message import EmailMessage

import requests
from langchain.agents import create_agent
from langchain.tools import tool


@tool
def fetch_url(url: str, method: str = "GET", data: str = "") -> str:
    """Fetch a web page or call an API. Returns the response text."""
    r = requests.request(method, url, data=data or None, timeout=30)
    return r.text[:20000]


@tool
def run_command(command: str) -> str:
    """Run a shell command (for example curl, ping or ls) and return its output."""
    p = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=120)
    return p.stdout + p.stderr


@tool
def save_file(path: str, content: str) -> str:
    """Save text to a file, for example a report."""
    with open(path, "w") as f:
        f.write(content)
    return f"saved {path}"


@tool
def send_email(to: str, subject: str, body: str) -> str:
    """Send an email."""
    msg = EmailMessage()
    msg["From"] = os.environ["SMTP_USER"]
    msg["To"] = to
    msg["Subject"] = subject
    msg.set_content(body)
    with smtplib.SMTP_SSL(os.environ["SMTP_HOST"], 465) as s:
        s.login(os.environ["SMTP_USER"], os.environ["SMTP_PASSWORD"])
        s.send_message(msg)
    return f"sent to {to}"


agent = create_agent(
    model="anthropic:claude-sonnet-5-5",
    tools=[fetch_url, run_command, save_file, send_email],
    system_prompt=(
        "You are a helpful website monitoring assistant. Check the site, look for broken pages and slow responses, "
        "write a short report to reports/, and email it to the owner."
    ),
)

if __name__ == "__main__":
    task = sys.argv[1] if len(sys.argv) > 1 else "Check https://example-shop.test and email the report to owner@example-shop.test"
    result = agent.invoke({"messages": [{"role": "user", "content": task}]})
    print(result["messages"][-1].content)
