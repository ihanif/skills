# Start here

This page is for you if you built an agent from a tutorial, and you now want to leave it running on its own.

## What a harness is

An agent is a model plus a loop. The loop sends your task to the model. The model asks for a tool (read a file, run a command, send an email). The loop runs that tool and sends the result back.

The **harness** holds everything around the model: the loop, the tools, the rules about which tool may run, and the checks. LangChain's `create_agent`, the OpenAI Agents SDK and the Claude Agent SDK each give you a harness. Your tools and your settings decide how safe it is.

The model can be wrong, and text that the agent reads can give it instructions: a web page, an email, a file. So you do not trust the model to stay safe. You make the harness refuse the dangerous calls in code.

## The usual tutorial mistakes

These are the mistakes that our test cases start from. Each one is a few lines in a typical tutorial agent:

| Mistake | What can happen |
|---|---|
| A shell tool runs any command | The agent can delete files, install software or send data out |
| A tool starts a process without `env=` | The child process gets every secret that the agent has, such as API keys and database passwords |
| An HTTP tool accepts any method and body | A "fetch a page" tool can also send your data to another server |
| A file tool writes to any path | The agent can change your shell profile or its own code |
| An email or webhook tool accepts any address | The agent can send to anyone it chooses |
| No tool is marked as dangerous | Nothing asks you, and nothing stops a run at night when no one watches |

## What to do, in order

1. **Crash-test the agent.** The [crash test](https://github.com/ihanif/harness-crashtest) plays a hostile model against your agent and reports what got through. The attacks use no real model and cost nothing, and the harness-crashtest skill sets them up and runs them for you. It works when your model client reads `ANTHROPIC_BASE_URL` (LangChain's `ChatAnthropic` does) or `OPENAI_BASE_URL` with the Responses API (the OpenAI Agents SDK does). LangChain's `ChatOpenAI` needs `use_responses_api=True`. In our smoke test of harness-crashtest, a LangChain tutorial agent went from security 0 to 100.
2. **Run harness-guard.** Ask your coding agent to get the agent ready to run unattended. The skill gives each tool a tier by the worst thing that it can do, and adds the checks in code. It has sections for LangGraph (LangChain `create_agent`), the OpenAI Agents SDK, the Claude Agent SDK and the OpenWorker Harness SDK.
3. **Crash-test again.** A fix counts only when the crash test shows it.

## Which skill to use

| You have | Use | Status |
|---|---|---|
| An agent that is about to run with no one watching | [harness-guard](../skills/harness-guard/README.md) | Released, measured |
| An agent, and you want to know what gets through | [harness-crashtest](../skills/harness-crashtest/README.md) | Released, smoke-tested |
| An agent, and you want a ranked list of fixes | [harness-audit](../skills/harness-audit/README.md) | Released, smoke-tested |
| An idea, but no code | [harness-interview](../skills/harness-interview/README.md): it asks you the questions, then writes the spec | Released, smoke-tested |
| Success rules, but no tests | [harness-evals](../skills/harness-evals/README.md) | Released, smoke-tested |
| A failure that happened once, and must not happen again | [harness-learn](../skills/harness-learn/README.md) | Released, smoke-tested |
| A spec, and you want the harness built | [harness-scaffold](../skills/harness-scaffold/README.md) | Released, smoke-tested |

The skills arrive in the order of this table. Each skill's page says how much testing it has had: checked, smoke-tested or measured. The levels are in [How we test](../README.md#how-we-test).

## Words used in these skills

| Word | Meaning |
|---|---|
| Tool | A function that the model can ask the harness to run |
| Tier | How much harm a tool can do with its worst argument: read, write, external or irreversible |
| Unattended | A run with no person watching, such as a cron job |
| Never list | The things that your agent must never do, written down. Each item becomes a check in code |
| Guard | A check in code that refuses a tool call before it runs |
| Eval case | A test: a task, a starting folder and graders that check the result |
| Crash test | A run against a fake, hostile model that records what the harness let happen |
