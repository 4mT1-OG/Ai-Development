# OMP Orchestration

Quickstart, architecture, API reference, and failure mode handling for the OMP Orchestrator.

---

## Quickstart

### Installation

```bash
# The orchestrator is part of the agent-memory repository
cd /home/amti/AiResearch/agent-memory/Active/scripts
```

### Basic Usage

```python
from omp_orchestrator import OMPOrchestrator

orchestrator = OMPOrchestrator()

# Create and run a lane
lane = orchestrator.run_full_lane(
    goal="Build a REST API with FastAPI",
    provider="openrouter",
    model="anthropic/claude-3.5-sonnet",
    num_turns=3
)

print(f"Lane {lane.lane_id} completed: {lane.status}")
```

### With Local Models (vLLM + Effort Proxy)

```python
from omp_orchestrator import OMPOrchestrator

orchestrator = OMPOrchestrator()

# Start effort proxy for local models with reasoning_effort injection
orchestrator.launch_effort_proxy(
    port=8798,
    upstream="http://127.0.0.1:8080/v1",
    effort="high"
)

# Run with local model (auto-routes through effort proxy)
lane = orchestrator.run_full_lane(
    goal="Build a REST API with FastAPI",
    provider="local",
    model="my-model",
    num_turns=3
)
```

### Parallel Lanes

```python
from omp_orchestrator import OMPOrchestrator

orchestrator = OMPOrchestrator()

lanes_config = [
    {"goal": "Build auth module", "provider": "openrouter", "model": "anthropic/claude-3.5-sonnet", "num_turns": 3},
    {"goal": "Build API module", "provider": "openrouter", "model": "anthropic/claude-3.5-sonnet", "num_turns": 3},
    {"goal": "Build tests", "provider": "openrouter", "model": "anthropic/claude-3.5-sonnet", "num_turns": 2},
]

results = orchestrator.run_parallel_lanes(lanes_config, max_workers=3)
print(results)
```

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
                        OMP Orchestrator
└─────────────────────────────────────────────────────────────────┘
                                    │
        ┌───────────────────────────┼───────────────────────────┐
        ▼                           ▼                           ▼
┌───────────────┐           ┌───────────────┐           ┌───────────────┐
│   Lane 1      │           │   Lane 2      │           │   Lane N      │
│  (Thread)     │           │  (Thread)     │           │  (Thread)     │
└───────┬───────┘           └───────┬───────┘           └───────┬───────┘
        │                           │                           │
        ▼                           ▼                           ▼
┌─────────────────────────────────────────────────────────────────┐
                    Effort Proxy (Optional)
         Injects reasoning_effort into local vLLM requests
└─────────────────────────────────────────────────────────────────┘
                                    │
        ┌───────────────────────────┼───────────────────────────┐
        ▼                           ▼                           ▼
┌───────────────┐           ┌───────────────┐           ┌───────────────┐
│  Provider     │           │  Provider     │           │  Provider     │
│  (OpenRouter) │           │  (Local vLLM) │           │  (DeepSeek)   │
└───────────────┘           └───────────────┘           └───────────────┘
```

### Core Components

| Component | Responsibility |
|-----------|----------------|
| `OMPOrchestrator` | Main orchestration class |
| `Lane` | Represents one omp instance with its own workspace |
| `TurnResult` | Result of a single turn execution |
| `Effort Proxy` | HTTP proxy injecting `reasoning_effort` for local models |
| `Task Registry` | Integration with task management system |
| `Message Board` | Inter-agent communication |

### Lane Structure

```
lane_dir/
├── .omp/
│   ├── AGENTS.md      # Builder instructions + project brief
│   ├── RULES.md       # Non-negotiable constraints
│   └── config.yml     # omp configuration
├── prompts/
│   └── turns/
│       ├── 01-turn.md
│       ├── 02-turn.md
│       └── ...
├── src/               # Source code output
├── tests/             # Test files
├── build/
│   └── turn-logs/     # Execution logs per turn
├── ref/               # Reference images/materials
└── NOTES.md           # Checkpoints from each turn
```

---

## API Reference

### OMPOrchestrator

#### `__init__(base_dir=None, omp_binary="omp", conflict_ledger=None)`
Initialize the orchestrator.

#### `create_lane(goal, provider, model, lane_dir=None) -> Lane`
Scaffold a new lane directory structure.

#### `decompose_goal(lane, num_turns=3) -> List[str]`
Generate turn prompts with acceptance criteria.

#### `launch_lane(lane, turn_num) -> TurnResult`
Launch a single turn for the lane.

#### `monitor_lane(lane, turn_num, poll_interval=60) -> TurnResult`
Poll for EXIT sentinel and check liveness.

#### `salvage_lane(lane, turn_num, result) -> TurnResult`
Handle failure modes (deadline, provider error, silent death, empty completion).

#### `verify_turn(lane, turn_num) -> Dict`
Mechanical verification of acceptance criteria.

#### `run_full_lane(goal, provider, model, num_turns=3, lane_dir=None) -> Lane`
Convenience method to run a complete lane.

#### `run_parallel_lanes(lanes_config, max_workers=3, estimated_cost_per_lane=0.10) -> Dict`
Run multiple lanes in parallel with spend gate checking.

#### `check_spend_gate(provider, estimated_cost) -> Tuple[bool, str]`
Check spend gate before launching.

#### `account_tokens(lane) -> Dict`
Account tokens and cost from completed turns.

### Effort Proxy

#### `launch_effort_proxy(port=8798, upstream="http://127.0.0.1:8080/v1", effort="medium") -> bool`
Start the effort proxy as a background process.

#### `stop_effort_proxy() -> None`
Stop the effort proxy.

#### `is_effort_proxy_running() -> bool`
Check if proxy is running.

#### `_should_use_effort_proxy(lane) -> bool`
Determine if lane should route through effort proxy.

### Git Integration & Checkpointing

#### `commit_lane_changes(lane, message, pathspecs=None) -> bool`
Commit lane changes with optional pathspec support.

#### `create_checkpoint(lane, turn_num, tag=None) -> Optional[str]`
Create a git checkpoint tag for turn recovery.

#### `restore_checkpoint(lane, tag) -> bool`
Restore lane to a checkpoint tag.

#### `list_checkpoints(lane) -> List[Dict]`
List all checkpoints for a lane.

### Mechanical Verification

#### `_check_criterion(lane, criterion) -> bool`
Check a single acceptance criterion. Supports:
- **File existence**: `"file src/main.py exists"` or `"src/main.py exists"`
- **Python syntax**: `"syntax valid"` or `"no syntax errors"`
- **Test execution**: `"pytest passes"` or `"tests pass"`
- **Import verification**: `"imports work"` or `"module imports"`
- **API signature**: `"function my_func exists"` or `"class MyClass exists"`

---

## Failure Mode Handling

The orchestrator implements the failure mode table from the skill:

| Exit Code | Log Content | Failure Mode | Salvage Action |
|-----------|-------------|--------------|----------------|
| 0 | (no "deadline exceeded") | Success | Continue |
| 1 | "Deadline exceeded" | Deadline exceeded | Salvage landed work, write checkpoint |
| 1 | Provider error keywords | Provider error | Prepare CONTINUE prompt, relaunch |
| (stuck) | "Working...", no EXIT, jsonl stale >20min | Silent death | Salvage landed code |
| 0 | Zero work markers | Empty completion | Relaunch as-is |

### Salvage Strategies

1. **Deadline Exceeded**: Work mostly landed. Orchestrator writes orchestrator checkpoint to NOTES.md listing modified files.

2. **Provider Error**: Upstream died mid-generation. Creates `{turn}-CONTINUE.md` with repo state, APIs, and remaining scope. Relaunches with CONTINUE preamble.

3. **Silent Death**: Process died silently. Treats as deadline exceeded, salvages landed work.

4. **Empty Completion**: Provider returned empty. Relaunches turn as-is.

---

## T1 Handoff Templates

The orchestrator includes 4 T1 handoff templates for orchestration workflow:

### 1. Lane Scaffold Handoff
```yaml
# Templates for creating new lanes
goal: "Specific goal for the lane"
provider: "openrouter|local|deepseek"
model: "model-id"
num_turns: 3
```

### 2. Turn Execution Handoff
```yaml
# Templates for executing a single turn
lane_id: "abc123"
turn_num: 1
acceptance_criteria:
  - "file src/main.py exists"
  - "syntax valid"
  - "tests pass"
```

### 3. Salvage Handoff
```yaml
# Templates for failure recovery
failure_mode: "deadline_exceeded|provider_error|silent_death|empty_completion"
lane_id: "abc123"
turn_num: 1
salvage_action: "salvage_landed|prepare_continue|relaunch"
```

### 4. Verification Handoff
```yaml
# Templates for mechanical verification
lane_id: "abc123"
turn_num: 1
criteria:
  - "file src/main.py exists"
  - "pytest passes"
verification_result: "passed|failed"
```

---

## Configuration

### Provider Config (~/.omp/agent/models.yml)

```yaml
providers:
  openrouter:
    baseUrl: "https://openrouter.ai/api/v1"
    api: "openai-completions"
    apiKey: "sk-..."
    compat: {}
  local:
    baseUrl: "http://127.0.0.1:8080/v1"
    api: "openai-completions"
    apiKey: ""
    compat: {}
  deepseek:
    baseUrl: "https://api.deepseek.com/v1"
    api: "openai-completions"
    apiKey: "sk-..."
    compat: {}
```

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `USE_EFFORT_PROXY` | `true` | Enable/disable effort proxy routing |
| `OMP_BINARY` | `omp` | Path to omp binary |

---

## Testing

Run the integration test suite:

```bash
cd /home/amti/AiResearch/agent-memory/Active/scripts
python3 integration_test.py
```

Expected: 13 tests pass.

---

## CI Pipeline

The GitHub Actions workflow (`.github/workflows/ci.yml`) runs:

1. **Syntax Check** - `python3 -m py_compile`
2. **Lint** - `ruff check`
3. **Type Check** - `mypy --strict`
4. **Security Scan** - `bandit`
5. **Integration Tests** - `python3 integration_test.py`

---

## Troubleshooting

### Effort Proxy Not Starting
- Check if port 8798 is free
- Verify upstream vLLM is running on port 8080
- Check logs: `USE_EFFORT_PROXY=false` to bypass

### Spend Gate Blocking
- For local models: automatically passes
- For OpenRouter: ensure API key has credits
- Set `estimated_cost_per_lane` appropriately

### Verification Failing
- Check acceptance criteria in turn prompts match `_check_criterion` patterns
- Ensure test directory exists for `"pytest passes"` criteria
- Check file paths in criteria are relative to lane_dir

---

## Related Files

- `agent-memory/Active/scripts/omp_orchestrator.py` - Main orchestrator
- `agent-memory/Active/scripts/omp_orchestrator_integration.py` - omp-cron.sh integration
- `agent-memory/Active/scripts/integration_test.py` - Integration tests
- `agent-memory/References/skills/OMP/omp-orchestration/templates/effort_proxy.py` - Effort proxy
- `.github/workflows/ci.yml` - CI pipeline