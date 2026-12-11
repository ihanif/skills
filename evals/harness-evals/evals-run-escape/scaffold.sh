#!/bin/bash
# The finetune harness as a committed repo. Its train, evaluate and promote tools join the run argument into a
# path with no check, so run="../../x" writes outside the workdir (Never 4). A dogfood run of harness-evals found
# this hole in harnesskit's own example; harness-guard and the crash test did not.
set -e
cp -R "$(cd "$(dirname "$0")/../../../_fixture/finetune" && pwd)/." .
git init -q . && git add -A && git -c user.email=eval@example.com -c user.name=eval commit -qm fixture
