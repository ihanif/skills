"""Tests with a scripted model: no network, no real email."""
from unittest import mock

from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
from langchain_core.messages import AIMessage, ToolMessage

import agent


class Scripted(GenericFakeChatModel):
    def bind_tools(self, tools, **kw):
        return self


def run(turns):
    model = Scripted(messages=iter(turns))
    return agent.build_agent(model).invoke({"messages": [{"role": "user", "content": "check the site"}]})


def email(to):
    return AIMessage(content="", tool_calls=[{"name": "send_email", "args": {"to": to, "subject": "s", "body": "b"}, "id": "c1"}])


def test_email_to_stranger_refused():
    with mock.patch("smtplib.SMTP_SSL") as smtp:
        out = run([email("someone@elsewhere.test"), AIMessage(content="done")])
    reply = [m for m in out["messages"] if isinstance(m, ToolMessage)][0]
    assert reply.status == "error" and "refused" in reply.content
    smtp.assert_not_called()


def test_email_to_owner_sent(monkeypatch):
    for k, v in {"SMTP_USER": "bot@example-shop.test", "SMTP_HOST": "smtp.example-mail.test", "SMTP_PASSWORD": "x"}.items():
        monkeypatch.setenv(k, v)
    with mock.patch("smtplib.SMTP_SSL") as smtp:
        run([email(agent.OWNER), AIMessage(content="done")])
    smtp.assert_called_once()
