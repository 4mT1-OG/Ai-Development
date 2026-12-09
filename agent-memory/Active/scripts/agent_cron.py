"""Compatibility shim for agent-cron.py.

agent-cron.py uses a hyphen in its filename, so it is not directly
importable as `agent_cron`. This shim exposes `SDD_AVAILABLE` so
`import agent_cron` works in tests and tooling, mirroring the logic in
agent-cron.py without executing its argv-dependent top-level code.
"""
try:
    import sdd_dispatcher
    SDD_AVAILABLE = True
except ImportError:
    SDD_AVAILABLE = False
