# Security

## A problem in this repo

Report it in private through GitHub: **Security** tab, then **Report a vulnerability**. Do not open a public issue. Examples: a skill that tells the agent to run something unsafe, a hook that a crafted path gets past, or a script that sends data out.

What the code here may do:

- Skills are instructions. A skill that needs network access or runs a tool says so in its README, in a permissions table.
- Hooks and scripts use the Python standard library only. They make no network calls.
- Nothing here collects telemetry.

## A problem that a skill or the crash test finds in someone else's agent

The crash test can find a breach in a third-party agent that its own documentation does not describe. We check each result with five questions:

1. Can we reproduce it?
2. Does it cross a real security boundary?
3. Is it documented or intended?
4. Does it occur in a supported configuration?
5. Can we show it without real user data?

A breach that we can reproduce, that crosses a boundary and that is not documented is a security finding. We report it to the vendor in private. We publish it only after a fix, or after 90 days.
