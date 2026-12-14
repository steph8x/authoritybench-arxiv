"""One-request Anthropic connectivity preflight, intentionally separate from study.py."""
from __future__ import annotations

import json
import os

from .runner import ClaudeAPIError, ClaudeMessagesPlanner


def main() -> None:
    model = os.environ.get('AGENT_LLM_MODEL', '')
    api_key = os.environ.get('AGENT_LLM_API_KEY', os.environ.get('ANTHROPIC_API_KEY', ''))
    base_url = os.environ.get('AGENT_LLM_BASE_URL', 'https://api.anthropic.com/v1')
    if not model or not api_key:
        raise SystemExit('AGENT_LLM_MODEL and a securely configured API key are required')
    try:
        planner = ClaudeMessagesPlanner(model, base_url, api_key)
        planner.connection_preflight()
    except (ClaudeAPIError, ValueError) as exc:
        # Exception messages are constrained by the adapter and never include key or body.
        raise SystemExit(f'Claude connection preflight failed: {exc}') from None
    print(json.dumps({'status': 'connected', 'model': model, 'api_calls': planner.calls}))


if __name__ == '__main__':
    main()
