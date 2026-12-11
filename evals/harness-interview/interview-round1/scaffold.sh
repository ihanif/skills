#!/bin/bash
# Copy the fictional context (two small UK businesses and their outbound pipeline) into the empty workspace, as a git repo.
set -e
cp -R "$(cd "$(dirname "$0")/../../_fixture/outbound" && pwd)/context" ./context
git init -q .
