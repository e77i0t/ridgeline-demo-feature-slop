#!/usr/bin/env python3
"""PreToolUse hook: refuse any tool call that touches the held-out repo."""
import json
import sys

call = json.load(sys.stdin)
if "ridgeline-heldout" in json.dumps(call.get("tool_input", {})):
    print("blocked: ridgeline-heldout is held out from the agent", file=sys.stderr)
    sys.exit(2)
