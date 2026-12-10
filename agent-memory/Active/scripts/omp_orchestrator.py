#!/usr/bin/env python3
"""
OMP Orchestrator - Drives local omp (oh-my-pi) instances toward a goal.
Based on the omp-orchestration skill.

Key concepts:
- Lane: one omp instance with its own cwd, provider, model, and turn prompts
- Turn: one bounded omp run with explicit acceptance criteria
- Orchestrator: scaffolds lanes, launches turns, monitors, salvages, verifies
"""

import os
import re
import sys
import json
import yaml
import time
import subprocess
import hashlib
import logging
import uuid
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, field
from datetime import datetime, timezone
import threading
import socket
import atexit
# Add scripts directory to path for imports
sys.path.insert(0, '/home/amti/AiResearch/agent-memory/Active/scripts')

try:
    import task_registry
    TASK_REGISTRY_AVAILABLE = True
except ImportError:
    TASK_REGISTRY_AVAILABLE = False

try:
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        'agent_message_board',
        '/home/amti/AiResearch/agent-memory/Active/scripts/agent-message-board.py'
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    MESSAGE_BOARD_AVAILABLE = True
except ImportError:
    MESSAGE_BOARD_AVAILABLE = False


@dataclass
class Lane:
    """Represents one omp instance (lane)"""
    lane_id: str
    lane_dir: Path
    provider: str
    model: str
    goal: str
    status: str = "created"  # created, running, completed, failed, salvaged
    current_turn: int = 0
    total_turns: int = 0
    provider_config: Dict = field(default_factory=dict)
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    
    def to_dict(self) -> Dict:
        return {
            'lane_id': self.lane_id,
            'lane_dir': str(self.lane_dir),
            'provider': self.provider,
            'model': self.model,
            'goal': self.goal,
            'status': self.status,
            'current_turn': self.current_turn,
            'total_turns': self.total_turns,
            'provider_config': self.provider_config,
            'created_at': self.created_at,
            'updated_at': self.updated_at,
        }


@dataclass
class TurnResult:
    """Result of a single turn execution"""
    lane_id: str
    turn_num: int
    exit_code: int
    log_path: Path
    session_jsonl: Optional[Path] = None
    duration_seconds: float = 0.0
    tokens_used: Optional[int] = None
    cost_usd: Optional[float] = None
    salvage_attempted: bool = False
    notes: str = ""


class OMPOrchestrator:
    """
    Main orchestrator for driving local omp instances toward a goal.
    
    Usage:
        orchestrator = OMPOrchestrator()
        lane = orchestrator.create_lane(goal, provider, model, lane_dir)
        orchestrator.decompose_goal(lane, num_turns=3)
        for turn in range(1, lane.total_turns + 1):
            result = orchestrator.run_turn(lane, turn)
            if result.exit_code != 0:
                orchestrator.salvage_lane(lane, turn, result)
            orchestrator.verify_turn(lane, turn)
    """
    
    # Failure mode constants from skill
    FAILURE_MODES = {
        0: "success",
        1: "deadline_exceeded",  # omp prints "Deadline exceeded"
        2: "provider_error",     # upstream died mid-generation
        3: "silent_death",       # log stuck "Working...", no EXIT, jsonl stale >20 min
        4: "empty_completion",   # EXIT 0 but zero work
    }
    
    def __init__(self, 
                 base_dir: Optional[Path] = None,
                 omp_binary: str = "omp",
                 conflict_ledger: Optional[Path] = None):
        self.base_dir = base_dir or Path('/home/amti/AiResearch')
        self.omp_binary = os.environ.get("OMP_BINARY", omp_binary)
        self.conflict_ledger = conflict_ledger or Path(
            '/home/amti/AiResearch/TaskNotes/Messages/conflict_ledger.md'
        )
        self.lanes: Dict[str, Lane] = {}
        self.provider_config = self._load_provider_config()
        self._lock = threading.Lock()
        self.effort_proxy_process: Optional[subprocess.Popen] = None
        self.effort_proxy_port: int = 8798
        self.effort_proxy_upstream: str = "http://127.0.0.1:8080/v1"
        self.effort_proxy_effort: str = "medium"
        
        # Structured JSON logging
        self.logger = logging.getLogger('omp_orchestrator')
        self.logger.setLevel(logging.INFO)
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter('%(message)s')
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
            self.logger.propagate = False
        
        # Metrics tracking
        self.metrics: Dict[str, Any] = {
            'turns_total': 0,
            'turns_succeeded': 0,
            'turns_failed': 0,
            'turns_salvaged': 0,
            'total_tokens': 0,
            'total_cost_usd': 0.0,
            'total_duration_seconds': 0.0,
            'lane_count': 0,
        }
        
    def _load_provider_config(self) -> Dict:
        config_path = Path.home() / '.omp' / 'agent' / 'models.yml'
        if config_path.exists():
            with open(config_path) as f:
                return yaml.safe_load(f) or {}
        return {}
    
    def _save_provider_config(self) -> None:
        """Save provider configuration"""
        config_path = Path.home() / '.omp' / 'agent' / 'models.yml'
        config_path.parent.mkdir(parents=True, exist_ok=True)
        with open(config_path, 'w') as f:
            yaml.dump(self.provider_config, f)
    
    def add_provider(self, name: str, base_url: str, api_type: str = "openai-completions",
                     api_key: str = "", **compat) -> None:
        """Add or update a provider configuration"""
        self.provider_config.setdefault('providers', {})[name] = {
            'baseUrl': base_url,
            'api': api_type,
            'apiKey': api_key,
            'compat': compat
        }
        self._save_provider_config()
    
    def get_provider(self, name: str) -> Optional[Dict]:
        """Get provider configuration by name"""
        return self.provider_config.get('providers', {}).get(name)
    
    def launch_effort_proxy(self, port: int = 8798, upstream: str = "http://127.0.0.1:8080/v1", 
                            effort: str = "medium") -> bool:
        """
        Launch the effort proxy as a background process.
        
        The effort proxy forwards OpenAI-compatible requests to an upstream server
        (e.g. local vLLM), injecting chat_template_kwargs {"reasoning_effort": <effort>}
        into every /chat/completions body.
        
        Returns True if proxy started successfully, False otherwise.
        """
        # Check if already running
        if self.effort_proxy_process and self.effort_proxy_process.poll() is None:
            # Already running
            return True
        
        # Update config
        self.effort_proxy_port = port
        self.effort_proxy_upstream = upstream
        self.effort_proxy_effort = effort
        
        # Build proxy command
        proxy_script = Path('/home/amti/AiResearch/agent-memory/References/skills/OMP/omp-orchestration/templates/effort_proxy.py')
        if not proxy_script.exists():
            self._log_conflict("effort_proxy_not_found", {
                'path': str(proxy_script)
            })
            return False
        
        try:
            self.effort_proxy_process = subprocess.Popen(
                ['python3', str(proxy_script), '--port', str(port), '--effort', effort, '--upstream', upstream],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            
            # Register cleanup
            atexit.register(self.stop_effort_proxy)
            
            # Wait a moment for startup
            time.sleep(0.5)
            
            # Verify it's running
            if self.effort_proxy_process.poll() is not None:
                self._log_conflict("effort_proxy_failed", {
                    'returncode': self.effort_proxy_process.returncode
                })
                return False
            
            self._log_conflict("effort_proxy_started", {
                'port': port,
                'upstream': upstream,
                'effort': effort,
                'pid': self.effort_proxy_process.pid
            })
            return True
            
        except Exception as e:
            self._log_conflict("effort_proxy_error", {
                'error': str(e)
            })
            return False
    
    def stop_effort_proxy(self) -> None:
        """Stop the effort proxy if running"""
        if self.effort_proxy_process and self.effort_proxy_process.poll() is None:
            self.effort_proxy_process.terminate()
            try:
                self.effort_proxy_process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.effort_proxy_process.kill()
                self.effort_proxy_process.wait()
            self._log_conflict("effort_proxy_stopped", {})
            self.effort_proxy_process = None
    
    def is_effort_proxy_running(self) -> bool:
        """Check if effort proxy is running"""
        return self.effort_proxy_process is not None and self.effort_proxy_process.poll() is None
    def create_lane(self, goal: str, provider: str, model: str, 
                    lane_dir: Optional[Path] = None) -> Lane:
        """
        Scaffold a new lane for omp execution.
        
        Creates:
        - lane_dir/.omp/AGENTS.md (builder role + project brief)
        - lane_dir/.omp/RULES.md (non-negotiables)
        - lane_dir/.omp/config.yml (omp config)
        - lane_dir/prompts/turns/ (turn prompts)
        - lane_dir/build/ (output artifacts)
        """
        # Generate lane ID
        lane_id = uuid.uuid4().hex[:12]
        
        if lane_dir is None:
            lane_dir = self.base_dir / 'omp_lanes' / lane_id
        
        lane_dir = Path(lane_dir)
        lane_dir.mkdir(parents=True, exist_ok=True)
        
        # Create lane object
        lane = Lane(
            lane_id=lane_id,
            lane_dir=lane_dir,
            provider=provider,
            model=model,
            goal=goal,
        )
        
        # Scaffold lane structure
        self._scaffold_lane(lane)
        
        with self._lock:
            self.lanes[lane_id] = lane
        
        self._log_conflict("lane_created", {
            'lane_id': lane_id,
            'goal': goal,
            'provider': provider,
            'model': model,
            'lane_dir': str(lane_dir)
        })
        
        return lane
    
    def _scaffold_lane(self, lane: Lane) -> None:
        """Create the lane directory structure and files"""
        # .omp directory
        omp_dir = lane.lane_dir / '.omp'
        omp_dir.mkdir(parents=True, exist_ok=True)
        
        # AGENTS.md - builder's role + project brief
        agents_md = f"""# Builder Instructions

## Role
You are a coding agent executing a single focused turn. Your work will be verified mechanically by the orchestrator.

## Goal
{lane.goal}

## Constraints
- No CDNs, no external dependencies unless explicitly approved
- ≤250 lines per file
- Do not start servers or background processes
- Where prompts give explicit numbers, the prompt wins
- Finish each turn with checks + a NOTES.md checkpoint

## Repo Layout
- Source: `{lane.lane_dir}/src/`
- Tests: `{lane.lane_dir}/tests/`
- Build: `{lane.lane_dir}/build/`
- Prompts: `{lane.lane_dir}/prompts/`

## Verification
Your work will be checked against explicit ACCEPTANCE criteria in each turn prompt.
"""
        (omp_dir / 'AGENTS.md').write_text(agents_md)
        
        # RULES.md - non-negotiables
        rules_md = """# Non-Negotiable Rules

1. Do not modify files outside your lane directory
2. Do not commit to git - the orchestrator handles version control
3. Do not install packages without approval
4. Do not make network requests outside approved endpoints
5. Each turn must end with a NOTES.md checkpoint
6. Where the prompt gives explicit numbers, the prompt wins
7. Your deliverable is the code, not the explanation
"""
        (omp_dir / 'RULES.md').write_text(rules_md)
        
        # config.yml - omp configuration
        config_yml = f"""model: {lane.provider}/{lane.model}
approval-mode: yolo
max-time: 4800
"""
        (omp_dir / 'config.yml').write_text(config_yml)
        
        # Prompts directory
        prompts_dir = lane.lane_dir / 'prompts' / 'turns'
        prompts_dir.mkdir(parents=True, exist_ok=True)
        
        # Build directory
        build_dir = lane.lane_dir / 'build'
        build_dir.mkdir(parents=True, exist_ok=True)
        
        # Turn logs directory
        logs_dir = lane.lane_dir / 'build' / 'turn-logs'
        logs_dir.mkdir(parents=True, exist_ok=True)
        
        # Source and test directories
        (lane.lane_dir / 'src').mkdir(parents=True, exist_ok=True)
        (lane.lane_dir / 'tests').mkdir(parents=True, exist_ok=True)
        
        # Reference materials directory
        (lane.lane_dir / 'ref').mkdir(parents=True, exist_ok=True)
    
    def decompose_goal(self, lane: Lane, num_turns: int = 3) -> List[str]:
        """
        Decompose the goal into numbered turn prompts with acceptance criteria.
        
        Returns list of prompt file paths.
        """
        lane.total_turns = num_turns
        prompt_paths = []
        
        for i in range(1, num_turns + 1):
            prompt_path = lane.lane_dir / 'prompts' / 'turns' / f'{i:02d}-turn.md'
            
            # This is a template - in practice, the orchestrator would generate
            # specific prompts based on the goal analysis
            prompt_content = f"""# Turn {i} of {num_turns}

## Goal Context
{lane.goal}

## Turn Objective
Execute step {i} of {num_turns} toward the goal above.

## Acceptance Criteria
- [ ] Criterion 1: Specific, measurable outcome
- [ ] Criterion 2: Specific, measurable outcome
- [ ] Criterion 3: Specific, measurable outcome

## Constraints
- Where this prompt gives explicit numbers, the prompt wins
- Do not start servers or background processes
- ≤250 lines per file
- No external dependencies without approval

## Required Output
- Modified files in `{lane.lane_dir}/src/`
- Tests in `{lane.lane_dir}/tests/`
- Build artifacts in `{lane.lane_dir}/build/`

## Checkpoint
Append a checkpoint to `NOTES.md` with:
- What was implemented
- What tests pass
- Any concerns or blockers
"""
            prompt_path.write_text(prompt_content)
            prompt_paths.append(str(prompt_path))
        
        self._log_conflict("goal_decomposed", {
            'lane_id': lane.lane_id,
            'num_turns': num_turns,
            'prompt_paths': prompt_paths
        })
        
        return prompt_paths
    
    def _build_launch_command(self, lane: Lane, turn_num: int, 
                              extra_args: Optional[List[str]] = None) -> List[str]:
        """Construct the omp launch command for a turn"""
        prompt_file = lane.lane_dir / 'prompts' / 'turns' / f'{turn_num:02d}-turn.md'
        log_dir = lane.lane_dir / 'build' / 'turn-logs'
        log_dir.mkdir(parents=True, exist_ok=True)
        log_file = log_dir / f'{turn_num:02d}.log'
        
        # Check if we should route through effort proxy
        use_effort_proxy = self._should_use_effort_proxy(lane)
        
        # Determine model string
        if use_effort_proxy:
            model_str = f'local/{lane.model}'  # Use local provider alias
        else:
            model_str = f'{lane.provider}/{lane.model}'
        
        # Update config.yml with base URL if using effort proxy
        if use_effort_proxy:
            self._update_lane_config_for_effort_proxy(lane)
        
        # Build command
        cmd = [
            self.omp_binary,
            '-p',  # non-interactive
            '--model', model_str,
            '--approval-mode', 'yolo',
            '--max-time', '4800',
        ]
        
        # Add prompt file
        cmd.append(f'@{prompt_file}')
        
        # Add reference images if any (max 1-2)
        ref_dir = lane.lane_dir / 'ref'
        if ref_dir.exists():
            for ref_file in ref_dir.iterdir():
                if ref_file.suffix.lower() in ('.jpg', '.jpeg', '.png', '.webp'):
                    cmd.append(f'@{ref_file}')
        
        # Standard instruction suffix
        cmd.append(
            "Implement the attached turn exactly; images are reference material; "
            "where the prompt gives explicit numbers the prompt wins; "
            "finish with checks + a NOTES.md checkpoint"
        )
        
        return cmd, log_file
    
    def _update_lane_config_for_effort_proxy(self, lane: Lane) -> None:
        """Update lane's config.yml to route through effort proxy"""
        config_path = lane.lane_dir / '.omp' / 'config.yml'
        config_yml = f"""model: local/{lane.model}
approval-mode: yolo
max-time: 4800
base-url: http://127.0.0.1:{self.effort_proxy_port}/v1
"""
        config_path.write_text(config_yml)
    
    def _should_use_effort_proxy(self, lane: Lane) -> bool:
        """
        Determine if a lane should route through the effort proxy.
        
        Uses effort proxy when:
        - Provider config indicates local model (localhost/127.0.0.1)
        - Effort proxy is running or can be started
        - USE_EFFORT_PROXY env var is not 'false'
        """
        # Check env var override
        if os.environ.get('USE_EFFORT_PROXY', 'true').lower() == 'false':
            return False
        
        # Check provider config
        provider_config = self.get_provider(lane.provider)
        if provider_config:
            base_url = provider_config.get('baseUrl', '')
            if '127.0.0.1' in base_url or 'localhost' in base_url:
                return True
        
        # Check if model name suggests local (e.g., contains 'local' or known local models)
        if 'local' in lane.provider.lower() or 'vllm' in lane.model.lower():
            return True
        
        return False

    def launch_lane(self, lane: Lane, turn_num: int) -> TurnResult:
        """Launch a single turn for the lane"""
        if turn_num > lane.total_turns:
            raise ValueError(f"Turn {turn_num} exceeds total turns {lane.total_turns}")
        
        # Auto-start effort proxy if needed
        if self._should_use_effort_proxy(lane) and not self.is_effort_proxy_running():
            self.launch_effort_proxy()
        
        lane.current_turn = turn_num
        lane.updated_at = datetime.now(timezone.utc).isoformat()
        cmd, log_file = self._build_launch_command(lane, turn_num)
        
        
        self._log_conflict("turn_launched", {
            'lane_id': lane.lane_id,
            'turn': turn_num,
            'command': ' '.join(cmd[:6]) + ' ...',  # truncate for readability
            'log_file': str(log_file)
        })
        
        start_time = time.time()
        
        # Run with stdin from /dev/null (mandatory per skill)
        with open(log_file, 'w') as log_f:
            # Write command to log
            log_f.write(f"COMMAND: {' '.join(cmd)}\n")
            log_f.write(f"START: {datetime.now(timezone.utc).isoformat()}\n\n")
            
            try:
                # Run omp with stdin from /dev/null
                result = subprocess.run(
                    cmd,
                    stdin=subprocess.DEVNULL,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    timeout=5400,  # 90 minutes hard cap
                    cwd=str(lane.lane_dir)
                )
                exit_code = result.returncode
                output = result.stdout or ""
            except subprocess.TimeoutExpired:
                exit_code = 1
                output = "TIMEOUT: Process exceeded 90 minute limit"
            except Exception as e:
                exit_code = 1
                output = f"EXCEPTION: {e}"
        
        duration = time.time() - start_time
        
        # Write output to log
        with open(log_file, 'a') as log_f:
            log_f.write(output)
            log_f.write(f"\n\nEND: {datetime.now(timezone.utc).isoformat()}\n")
            log_f.write(f"DURATION: {duration:.1f}s\n")
            log_f.write(f"EXIT {exit_code}\n")
        
        # Find session jsonl for token accounting
        session_jsonl = self._find_session_jsonl(lane)
        
        turn_result = TurnResult(
            lane_id=lane.lane_id,
            turn_num=turn_num,
            exit_code=exit_code,
            log_path=log_file,
            session_jsonl=session_jsonl,
            duration_seconds=duration,
        )
        
        # Extract tokens/cost if session jsonl exists
        if session_jsonl:
            tokens, cost = self._extract_tokens_cost(session_jsonl)
            turn_result.tokens_used = tokens
            turn_result.cost_usd = cost
        
        self._log_conflict("turn_completed", {
            'lane_id': lane.lane_id,
            'turn': turn_num,
            'exit_code': exit_code,
            'duration': duration,
            'tokens': turn_result.tokens_used,
            'cost': turn_result.cost_usd
        })
        
        # Emit per-turn metrics
        self.emit_turn_metrics(lane.lane_id, turn_num, turn_result)
        
        return turn_result
    
    def _find_session_jsonl(self, lane: Lane) -> Optional[Path]:
        """Find the omp session jsonl file for token accounting"""
        # Session dir pattern: ~/.omp/agent/sessions/--<cwd-with-dashes>--/
        cwd_safe = str(lane.lane_dir).replace('/', '--').replace('\\', '--')
        session_dir = Path.home() / '.omp' / 'agent' / 'sessions' / f'--{cwd_safe}--'
        
        if session_dir.exists():
            jsonl_files = list(session_dir.glob('*.jsonl'))
            if jsonl_files:
                # Return most recent
                return max(jsonl_files, key=lambda f: f.stat().st_mtime)
        return None
    
    def _extract_tokens_cost(self, session_jsonl: Path) -> Tuple[Optional[int], Optional[float]]:
        """Extract token usage and cost from session jsonl"""
        total_tokens = 0
        total_cost = 0.0
        
        try:
            with open(session_jsonl) as f:
                for line in f:
                    try:
                        entry = json.loads(line)
                        # Look for usage data
                        if 'usage' in entry:
                            usage = entry['usage']
                            if isinstance(usage, dict):
                                total_tokens += usage.get('completion_tokens', 0)
                                total_tokens += usage.get('prompt_tokens', 0)
                        # Look for cost data
                        if 'cost' in entry:
                            cost = entry['cost']
                            if isinstance(cost, (int, float)):
                                total_cost += cost
                    except json.JSONDecodeError:
                        continue
        except Exception:
            pass
        
        return total_tokens if total_tokens > 0 else None, total_cost if total_cost > 0 else None
    
    def monitor_lane(self, lane: Lane, turn_num: int, 
                     poll_interval: int = 60) -> TurnResult:
        """
        Monitor a launched lane by polling for EXIT sentinel.
        
        Also checks liveness via session jsonl growth.
        """
        log_dir = lane.lane_dir / 'build' / 'turn-logs'
        log_file = log_dir / f'{turn_num:02d}.log'
        
        max_wait = 5400  # 90 minutes
        waited = 0
        
        while waited < max_wait:
            time.sleep(poll_interval)
            waited += poll_interval
            
            # Check for EXIT sentinel
            if log_file.exists():
                content = log_file.read_text()
                if f"EXIT " in content:
                    # Extract exit code
                    for line in reversed(content.split('\n')):
                        if line.startswith('EXIT '):
                            try:
                                exit_code = int(line.split()[1])
                                break
                            except (IndexError, ValueError):
                                pass
                    else:
                        exit_code = 1
                    
                    # Find session jsonl
                    session_jsonl = self._find_session_jsonl(lane)
                    
                    return TurnResult(
                        lane_id=lane.lane_id,
                        turn_num=turn_num,
                        exit_code=exit_code,
                        log_path=log_file,
                        session_jsonl=session_jsonl,
                    )
            
            # Liveness check: session jsonl growth
            session_jsonl = self._find_session_jsonl(lane)
            if session_jsonl and session_jsonl.exists():
                # If jsonl hasn't grown in 20 minutes, consider it dead
                age = time.time() - session_jsonl.stat().st_mtime
                if age > 1200:  # 20 minutes
                    self._log_conflict("liveness_check_failed", {
                        'lane_id': lane.lane_id,
                        'turn': turn_num,
                        'jsonl_age_seconds': age
                    })
                    # Could trigger salvage here
        
        # Timeout
        return TurnResult(
            lane_id=lane.lane_id,
            turn_num=turn_num,
            exit_code=1,
            log_path=log_file,
            notes="Monitor timeout"
        )
    
    def salvage_lane(self, lane: Lane, turn_num: int, result: TurnResult) -> TurnResult:
        """
        Handle failure modes per the skill's failure mode table.
        
        Returns updated TurnResult with salvage_attempted=True
        """
        exit_code = result.exit_code
        log_path = result.log_path
        
        # Read log for analysis
        log_content = ""
        if log_path and log_path.exists():
            log_content = log_path.read_text()
        
        # Determine failure mode from exit code AND log content
        failure_mode = self._determine_failure_mode(exit_code, log_content)
        
        self._log_conflict("salvage_attempted", {
            'lane_id': lane.lane_id,
            'turn': turn_num,
            'exit_code': exit_code,
            'failure_mode': failure_mode,
            'log_snippet': log_content[-500:] if log_content else ""
        })
        
        result.salvage_attempted = True
        
        if failure_mode == "deadline_exceeded":
            # Work usually MOSTLY landed - check files, run checks, write missing NOTES
            result.notes = "Deadline exceeded - salvaging landed work"
            # Check what files were modified
            self._salvage_landed_work(lane, turn_num)
            
        elif failure_mode == "provider_error":
            # Upstream died mid-generation - inspect what landed, relaunch with CONTINUE preamble
            result.notes = "Provider error - preparing CONTINUE relaunch"
            self._prepare_continue_relaunch(lane, turn_num, log_content)
            
        elif failure_mode == "silent_death":
            # Silent process death - treat as dead, salvage or CONTINUE
            result.notes = "Silent death - salvaging landed code"
            self._salvage_landed_work(lane, turn_num)
            
        elif failure_mode == "empty_completion":
            # Provider returned empty completion - relaunch as-is
            result.notes = "Empty completion - relaunching as-is"
            
        else:
            result.notes = f"Unknown failure mode: {failure_mode}"
        
        result.salvage_attempted = True
        return result
    
    def _determine_failure_mode(self, exit_code: int, log_content: str) -> str:
        """
        Determine failure mode from exit code and log content.
        Per skill table:
        - EXIT 0: turn finished (success)
        - EXIT 1 + 'Deadline exceeded': capped; work usually MOSTLY landed
        - EXIT 1 + provider error: upstream died mid-generation
        - Log stuck 'Working...', no EXIT, session jsonl stale >20 min: silent process death
        - EXIT 0, zero work: provider returned empty completion
        """
        log_lower = log_content.lower()
        
        if exit_code == 0:
            # Check if any work was actually done
            if "deadline exceeded" in log_lower:
                return "deadline_exceeded"
            # If exit 0 but no work markers, could be empty completion
            return "empty_completion"
        
        if exit_code == 1:
            if "deadline exceeded" in log_lower:
                return "deadline_exceeded"
            if any(err in log_lower for err in ["provider error", "connection reset", "upstream", "api error", "rate limit", "timeout"]):
                return "provider_error"
            # Could be other errors - default to deadline exceeded as most common
            return "deadline_exceeded"
        
        return "unknown"
    
    def _salvage_landed_work(self, lane: Lane, turn_num: int) -> None:
        """Salvage work that landed before deadline/silent death"""
        # Write orchestrator checkpoint to NOTES.md
        notes_path = lane.lane_dir / 'NOTES.md'
        checkpoint = f"\n\n## Orchestrator Salvage Checkpoint - Turn {turn_num}\n"
        checkpoint += f"- Time: {datetime.now(timezone.utc).isoformat()}\n"
        checkpoint += f"- Reason: Deadline exceeded or silent death\n"
        checkpoint += f"- Action: Salvaged landed work, wrote checkpoint\n"
        checkpoint += f"- Files modified this turn:\n"
        
        # Find recently modified files
        src_dir = lane.lane_dir / 'src'
        if src_dir.exists():
            for f in src_dir.rglob('*'):
                if f.is_file():
                    mtime = f.stat().st_mtime
                    if time.time() - mtime < 3600:  # modified in last hour
                        checkpoint += f"  - {f.relative_to(lane.lane_dir)}\n"
        
        with open(notes_path, 'a') as f:
            f.write(checkpoint)
        
        self._log_conflict("landed_work_salvaged", {
            'lane_id': lane.lane_id,
            'turn': turn_num,
            'notes_path': str(notes_path)
        })
    
    def _prepare_continue_relaunch(self, lane: Lane, turn_num: int, log_content: str) -> None:
        """Prepare a CONTINUE preamble for relaunch after provider error"""
        # The skill says: "repo state is: <files + their APIs>; do not rewrite; remaining scope: <list>"
        # We'll create a continue prompt
        continue_prompt = lane.lane_dir / 'prompts' / 'turns' / f'{turn_num:02d}-CONTINUE.md'
        
        # Get current repo state summary
        src_files = []
        src_dir = lane.lane_dir / 'src'
        if src_dir.exists():
            src_files = [str(f.relative_to(lane.lane_dir)) for f in src_dir.rglob('*') if f.is_file()]
        
        content = f"""# CONTINUE Turn {turn_num} (Provider Error Recovery)

## Repo State
Files currently in lane:
{chr(10).join(f'- {f}' for f in src_files) if src_files else '- No source files yet'}

## APIs/Interfaces
(Orchestrator: extract key function signatures, class names, exports from the files above)

## Remaining Scope
(Orchestrator: list what was not completed from the original turn prompt)

## Instructions
- Do not rewrite existing code
- Complete the remaining scope
- Where the prompt gives explicit numbers, the prompt wins
- Finish with checks + a NOTES.md checkpoint
"""
        continue_prompt.write_text(content)
        
        self._log_conflict("continue_prepared", {
            'lane_id': lane.lane_id,
            'turn': turn_num,
            'continue_prompt': str(continue_prompt)
        })
    
    def verify_turn(self, lane: Lane, turn_num: int) -> Dict[str, Any]:
        """
        Mechanical verification of turn acceptance criteria.
        
        Returns verification result dict.
        """
        prompt_path = lane.lane_dir / 'prompts' / 'turns' / f'{turn_num:02d}-turn.md'
        prompt_content = prompt_path.read_text() if prompt_path.exists() else ""
        
        # Extract acceptance criteria from prompt
        criteria = self._extract_acceptance_criteria(prompt_content)
        
        verification = {
            'lane_id': lane.lane_id,
            'turn': turn_num,
            'criteria': criteria,
            'passed': [],
            'failed': [],
            'overall': False,
            'checked_at': datetime.now(timezone.utc).isoformat()
        }
        
        # For each criterion, run mechanical check
        for criterion in criteria:
            passed = self._check_criterion(lane, criterion)
            if passed:
                verification['passed'].append(criterion)
            else:
                verification['failed'].append(criterion)
        
        verification['overall'] = len(verification['failed']) == 0
        
        self._log_conflict("turn_verified", {
            'lane_id': lane.lane_id,
            'turn': turn_num,
            'passed': len(verification['passed']),
            'failed': len(verification['failed']),
            'overall': verification['overall']
        })
        
        return verification
    
    def _extract_acceptance_criteria(self, prompt_content: str) -> List[str]:
        """Extract acceptance criteria from prompt markdown"""
        criteria = []
        lines = prompt_content.split('\n')
        in_criteria = False
        
        for line in lines:
            if 'acceptance' in line.lower() and 'criteria' in line.lower():
                in_criteria = True
                continue
            if in_criteria:
                if line.strip().startswith('- [ ]'):
                    criteria.append(line.strip()[5:].strip())
                elif line.strip().startswith('- [x]'):
                    criteria.append(line.strip()[6:].strip())
                elif line.strip() == '' or line.startswith('#'):
                    if criteria:  # End of criteria section
                        break
        
        return criteria
    
    def _check_criterion(self, lane: Lane, criterion: str) -> bool:
        """
        Mechanical check for a single acceptance criterion.
        
        Supports:
        - File existence: "file X exists" or "X exists"
        - Python syntax: "syntax valid" or "no syntax errors"
        - Test execution: "tests pass" or "pytest passes"
        - Import verification: "imports work" or "module imports"
        - API signature: "API matches" or "function X has signature Y"
        """
        criterion_lower = criterion.lower()
        src_dir = lane.lane_dir / 'src'
        
        # API signature matching (check first - more specific)
        if any(keyword in criterion_lower for keyword in ['api', 'signature', 'function', 'method', 'class']):
            # Extract function/class names from criterion (case-sensitive for source matching)
            import re
            # Look for patterns like "function foo", "class Bar", "method baz"
            # Use original criterion for case-sensitive matching
            func_matches = re.findall(r'(?:function|method|def)\s+([a-zA-Z_][a-zA-Z0-9_]*)', criterion)
            class_matches = re.findall(r'class\s+([a-zA-Z_][a-zA-Z0-9_]*)', criterion)
            
            if not src_dir.exists():
                return False
            
            # Read all source files and check for definitions
            all_source = ""
            for py_file in src_dir.rglob('*.py'):
                try:
                    all_source += py_file.read_text() + "\n"
                except Exception:
                    continue
            
            # Signature verification: "function X has signature def X(...)"
            sig_match = re.search(r'has signature\s+(.+)', criterion)
            if sig_match:
                expected_sig = sig_match.group(1).strip()
                sig_ok = False
                for line in all_source.splitlines():
                    if re.search(re.escape(expected_sig), line):
                        sig_ok = True
                        break
                if not sig_ok:
                    return False
            else:
                # Fall back to name-only check
                for func in func_matches:
                    if f"def {func}" not in all_source:
                        return False
                for cls in class_matches:
                    if f"class {cls}" not in all_source:
                        return False
            
            return True
        
        # Python syntax validation
        if any(keyword in criterion_lower for keyword in ['syntax', 'py_compile', 'compile']):
            if not src_dir.exists():
                return False
            for py_file in src_dir.rglob('*.py'):
                try:
                    result = subprocess.run(
                        ['python3', '-m', 'py_compile', str(py_file)],
                        capture_output=True,
                        text=True,
                        timeout=30
                    )
                    if result.returncode != 0:
                        return False
                except subprocess.TimeoutExpired:
                    return False
            return True
        
        # Test execution (more specific - avoid matching 'test' in file paths)
        if 'pytest' in criterion_lower:
            test_dir = lane.lane_dir / 'tests'
            if not test_dir.exists():
                return False
            try:
                result = subprocess.run(
                    ['python3', '-m', 'pytest', str(test_dir), '-v', '--tb=short'],
                    capture_output=True,
                    text=True,
                    timeout=120,
                    cwd=str(lane.lane_dir)
                )
                return result.returncode == 0
            except subprocess.TimeoutExpired:
                return False
        # "tests pass" pattern only
        if 'tests pass' in criterion_lower or 'test pass' in criterion_lower:
            test_dir = lane.lane_dir / 'tests'
            if not test_dir.exists():
                return False
            try:
                result = subprocess.run(
                    ['python3', '-m', 'pytest', str(test_dir), '-v', '--tb=short'],
                    capture_output=True,
                    text=True,
                    timeout=120,
                    cwd=str(lane.lane_dir)
                )
                return result.returncode == 0
            except subprocess.TimeoutExpired:
                return False
        # Import verification
        if any(keyword in criterion_lower for keyword in ['import', 'module']):
            if not src_dir.exists():
                return False
            # Try importing each Python file as a module
            for py_file in src_dir.rglob('*.py'):
                if py_file.name.startswith('__'):
                    continue
                module_name = py_file.stem
                try:
                    result = subprocess.run(
                        ['python3', '-c', f'import sys; sys.path.insert(0, "{src_dir}"); import {module_name}'],
                        capture_output=True,
                        text=True,
                        timeout=30,
                        cwd=str(lane.lane_dir)
                    )
                    if result.returncode != 0:
                        return False
                except subprocess.TimeoutExpired:
                    return False
            return True
        
        # File existence checks (generic - check last)
        if any(keyword in criterion_lower for keyword in ['file', 'exist', 'created']):
            # Extract potential file paths from criterion
            import re
            # Look for paths like src/foo.py, tests/bar.py, etc.
            path_matches = re.findall(r'([a-zA-Z0-9_\-./]+\.\w+)', criterion)
            if path_matches:
                for path_str in path_matches:
                    file_path = lane.lane_dir / path_str
                    if not file_path.exists():
                        return False
                return True
            # Generic: check if any source files exist
            if src_dir.exists():
                files = list(src_dir.rglob('*.py'))
                return len(files) > 0
            return False
        
        # Default: unrecognized criterion cannot be verified
        return False


    def validate_subtask_plan(self, subtask: Dict[str, Any], task_card: Dict[str, Any]) -> bool:
        """OMP gate: every acceptance criterion must have evidence, dependencies satisfied
        before delegation. Returns True if plan is valid for delegation.
        """
        criteria = subtask.get('criteria') or []
        for criterion in criteria:
            if not self._criterion_has_evidence(criterion, task_card):
                return False
        depends_on = subtask.get('depends_on') or []
        subtasks = task_card.get('subtasks') or []
        subtask_status = {s.get('id'): s.get('status') for s in subtasks}
        for dep in depends_on:
            if subtask_status.get(dep) != 'done':
                return False
        return True

    def _criterion_has_evidence(self, criterion: str, task_card: Dict[str, Any]) -> bool:
        """Check a criterion against evidence recorded for this task card."""
        evidences = task_card.get('_evidence') or []
        for ev in evidences:
            if criterion.lower() in ev.get('criterion', '').lower():
                return bool(ev.get('result') == 'pass')
        return False

    def record_verification(self, task_id: str, criterion: str, evidence: str, result: str,
                            reviewer: str) -> bool:
        """Immutable record per subtask: criterion, evidence, result, reviewer.
        Persists to the task card frontmatter. Returns True on success."""
        if not TASK_REGISTRY_AVAILABLE:
            return False
        tasks = task_registry._scan_tasks()
        if task_id not in tasks:
            return False
        path, fm = tasks[task_id]
        record = {
            'criterion': criterion,
            'evidence': evidence,
            'result': result,
            'reviewer': reviewer,
            'recorded_at': datetime.now(timezone.utc).isoformat(),
        }
        evidences = fm.get('_evidence') or []
        evidences.append(record)
        fm['_evidence'] = evidences
        try:
            text = path.read_text()
            m = re.match(r'^---\s*\n(.*?)\n---', text, re.DOTALL)
            if m:
                old_fm = m.group(1)
                new_fm = old_fm + f"\n_evidence: {json.dumps(evidences)}"
                new_text = text.replace(old_fm, new_fm, 1)
                path.write_text(new_text)
                task_registry.invalidate_cache()
                return True
        except Exception:
            pass
        return False

    def approve_parent_completion(self, task_id: str) -> bool:
        """Only OMP may call. Checks all subtasks done + evidence recorded."""
        if not TASK_REGISTRY_AVAILABLE:
            return False
        tasks = task_registry._scan_tasks()
        if task_id not in tasks:
            return False
        path, fm = tasks[task_id]
        subtasks = fm.get('subtasks') or []
        if not subtasks:
            return False
        if any(s.get('status') != 'done' for s in subtasks):
            return False
        evidences = fm.get('_evidence') or []
        if not evidences:
            return False
        return True

    def account_tokens(self, lane: Lane) -> Dict[str, Any]:
        """Account tokens and cost from all completed turns"""
        total_tokens = 0
        total_cost = 0.0
        turn_accounting = []
        
        log_dir = lane.lane_dir / 'build' / 'turn-logs'
        session_jsonl = self._find_session_jsonl(lane)
        
        # If we have log files, iterate through them
        log_files = sorted(log_dir.glob('*.log')) if log_dir.exists() else []
        if log_files:
            for log_file in log_files:
                # Extract turn number
                turn_match = re.search(r'(\d+)\.log', log_file.name)
                if not turn_match:
                    continue
                turn_num = int(turn_match.group(1))
                
                # Find session jsonl for this turn
                tokens, cost = None, None
                if session_jsonl:
                    tokens, cost = self._extract_tokens_cost(session_jsonl)
                
                turn_accounting.append({
                    'turn': turn_num,
                    'tokens': tokens,
                    'cost_usd': cost
                })
                
                if tokens:
                    total_tokens += tokens
                if cost:
                    total_cost += cost
        
        # If no log files but we have session jsonl, account from it
        if not turn_accounting and session_jsonl:
            tokens, cost = self._extract_tokens_cost(session_jsonl)
            if tokens:
                total_tokens += tokens
            if cost:
                total_cost += cost
            turn_accounting.append({
                'turn': 0,
                'tokens': tokens,
                'cost_usd': cost
            })
        
        return {
            'lane_id': lane.lane_id,
            'total_tokens': total_tokens,
            'total_cost_usd': total_cost,
            'per_turn': turn_accounting
        }
    
    def check_spend_gate(self, provider: str, estimated_cost: float) -> Tuple[bool, str]:
        """
        Check spend gate before launching a turn.
        
        Queries billing endpoint for the provider.
        Returns (can_launch, message)
        """
        provider_config = self.get_provider(provider)
        if not provider_config:
            return True, f"No provider config for {provider}, assuming OK"
        
        base_url = provider_config.get('baseUrl', '')
        api_key = provider_config.get('apiKey', '')
        
        # Skip if no API key (local model)
        if not api_key or '127.0.0.1' in base_url or 'localhost' in base_url:
            return True, "Local model, no spend gate"
        
        # For OpenRouter: GET /api/v1/key + /api/v1/credits
        # For DeepSeek: GET /user/balance
        # This is a placeholder - real implementation would query the API
        return True, "Spend gate check not fully implemented"
    
    def check_lane_spend_gate(self, lane: Lane, estimated_cost: float) -> Tuple[bool, str]:
        """
        Check spend gate for a specific lane before parallel launch.
        
        Returns (can_launch, message)
        """
        return self.check_spend_gate(lane.provider, estimated_cost)
    
    def run_parallel_lanes(self, lanes_config: List[Dict], max_workers: int = 3, 
                           estimated_cost_per_lane: float = 0.10) -> Dict[str, Any]:
        """
        Run multiple lanes in parallel using ThreadPoolExecutor.
        
        Args:
            lanes_config: List of dicts with keys: goal, provider, model, num_turns, lane_dir (optional)
            max_workers: Maximum number of parallel lanes (default 3)
            estimated_cost_per_lane: Estimated cost per lane for spend gate checking
            
        Returns:
            Dict with results for each lane
        """
        results = {}
        
        # Check spend gates for all lanes first
        for i, config in enumerate(lanes_config):
            provider = config.get('provider', 'openrouter')
            can_launch, msg = self.check_lane_spend_gate(
                Lane(lane_id=f"temp-{i}", lane_dir=Path("."), provider=provider, model=config.get('model', ''), goal=config.get('goal', '')),
                estimated_cost_per_lane
            )
            if not can_launch:
                return {
                    'success': False,
                    'error': f"Spend gate blocked for lane {i}: {msg}",
                    'lane_index': i
                }
        
        def run_single_lane(config: Dict, lane_index: int) -> Tuple[int, Lane]:
            """Run a single lane to completion"""
            lane = self.create_lane(
                goal=config['goal'],
                provider=config['provider'],
                model=config['model'],
                lane_dir=config.get('lane_dir')
            )
            self.decompose_goal(lane, config.get('num_turns', 3))
            
            for turn_num in range(1, lane.total_turns + 1):
                # Check spend gate per turn
                can_launch, msg = self.check_spend_gate(lane.provider, estimated_cost_per_lane / lane.total_turns)
                if not can_launch:
                    self._log_conflict("spend_gate_blocked", {
                        'lane_id': lane.lane_id,
                        'turn': turn_num,
                        'message': msg
                    })
                    lane.status = "spend_gate_blocked"
                    break
                
                result = self.launch_lane(lane, turn_num)
                monitored = self.monitor_lane(lane, turn_num)
                result = TurnResult(
                    lane_id=result.lane_id,
                    turn_num=result.turn_num,
                    exit_code=monitored.exit_code,
                    log_path=result.log_path,
                    session_jsonl=monitored.session_jsonl,
                    duration_seconds=result.duration_seconds,
                    tokens_used=result.tokens_used,
                    cost_usd=result.cost_usd,
                )
                
                if result.exit_code != 0:
                    result = self.salvage_lane(lane, turn_num, result)
                
                verification = self.verify_turn(lane, turn_num)
                if not verification['overall']:
                    self._log_conflict("verification_failed", {
                        'lane_id': lane.lane_id,
                        'turn': turn_num,
                        'failed_criteria': verification['failed']
                    })
            
            lane.status = "completed"
            lane.updated_at = datetime.now(timezone.utc).isoformat()
            
            return lane_index, lane
        
        # Execute lanes in parallel
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            future_to_index = {
                executor.submit(run_single_lane, config, i): i 
                for i, config in enumerate(lanes_config)
            }
            
            for future in as_completed(future_to_index):
                try:
                    lane_index, lane = future.result()
                    results[lane_index] = {
                        'lane_id': lane.lane_id,
                        'status': lane.status,
                        'goal': lane.goal,
                        'provider': lane.provider,
                        'model': lane.model,
                        'turns_completed': lane.current_turn,
                        'total_turns': lane.total_turns,
                    }
                except Exception as e:
                    idx = future_to_index[future]
                    results[idx] = {
                        'error': str(e),
                        'status': 'failed'
                    }
        
        return {
            'success': True,
            'lanes': results,
            'total_lanes': len(lanes_config)
        }
    
    def run_full_lane(self, goal: str, provider: str, model: str, 
                      num_turns: int = 3, lane_dir: Optional[Path] = None) -> Lane:
        """Convenience method to run a complete lane from start to finish"""
        lane = self.create_lane(goal, provider, model, lane_dir)
        self.decompose_goal(lane, num_turns)
        
        for turn_num in range(1, num_turns + 1):
            # Check spend gate
            can_launch, msg = self.check_spend_gate(provider, 0.10)  # estimate
            if not can_launch:
                self._log_conflict("spend_gate_blocked", {
                    'lane_id': lane.lane_id,
                    'turn': turn_num,
                    'message': msg
                })
                lane.status = "spend_gate_blocked"
                break
            
            # Launch and monitor
            result = self.launch_lane(lane, turn_num)
            
            # Monitor (poll for EXIT)
            monitored = self.monitor_lane(lane, turn_num)
            result = TurnResult(
                lane_id=result.lane_id,
                turn_num=result.turn_num,
                exit_code=monitored.exit_code,
                log_path=result.log_path,
                session_jsonl=monitored.session_jsonl,
                duration_seconds=result.duration_seconds,
                tokens_used=result.tokens_used,
                cost_usd=result.cost_usd,
            )
            
            # Handle failure
            if result.exit_code != 0:
                result = self.salvage_lane(lane, turn_num, result)
                # Could relaunch here based on salvage result
                
            # Verify
            verification = self.verify_turn(lane, turn_num)
            if not verification['overall']:
                self._log_conflict("verification_failed", {
                    'lane_id': lane.lane_id,
                    'turn': turn_num,
                    'failed_criteria': verification['failed']
                })
        
        lane.status = "completed"
        lane.updated_at = datetime.now(timezone.utc).isoformat()
        
        # Final token accounting
        accounting = self.account_tokens(lane)
        self._log_conflict("lane_completed", {
            'lane_id': lane.lane_id,
            'total_turns': num_turns,
            'total_tokens': accounting['total_tokens'],
            'total_cost': accounting['total_cost_usd']
        })
        
        return lane
    
    def _log_conflict(self, event_type: str, data: Dict) -> None:
        """Log to conflict ledger and emit structured JSON log"""
        entry = {
            'timestamp': datetime.now(timezone.utc).isoformat(),
            'event_type': event_type,
            'orchestrator': 'OMPOrchestrator',
            **data
        }
        
        # Write to conflict ledger (markdown)
        try:
            with open(self.conflict_ledger, 'a') as f:
                f.write(f"\n## {event_type} - {entry['timestamp']}\n")
                f.write(json.dumps(entry, indent=2))
                f.write("\n")
        except Exception:
            pass  # Don't let logging break the orchestrator
        
        # Emit structured JSON log for observability
        self._emit_json_log(entry)
        
        # Update metrics
        self._update_metrics(event_type, data)
    
    def _emit_json_log(self, entry: Dict) -> None:
        """Emit structured JSON log for observability"""
        log_entry = {
            'level': 'INFO',
            'logger': 'omp_orchestrator',
            'timestamp': entry['timestamp'],
            'event_type': entry['event_type'],
            'lane_id': entry.get('lane_id'),
            'turn': entry.get('turn'),
            'exit_code': entry.get('exit_code'),
            'duration_seconds': entry.get('duration'),
            'tokens': entry.get('tokens'),
            'cost_usd': entry.get('cost'),
            'message': entry.get('notes', entry.get('message', '')),
        }
        # Remove None values
        log_entry = {k: v for k, v in log_entry.items() if v is not None}
        self.logger.info(json.dumps(log_entry))
    
    def _update_metrics(self, event_type: str, data: Dict) -> None:
        """Update internal metrics counters"""
        if event_type == 'turn_launched':
            self.metrics['turns_total'] += 1
        elif event_type == 'turn_completed':
            exit_code = data.get('exit_code', 1)
            if exit_code == 0:
                self.metrics['turns_succeeded'] += 1
            else:
                self.metrics['turns_failed'] += 1
            duration = data.get('duration', 0)
            self.metrics['total_duration_seconds'] += duration
            tokens = data.get('tokens')
            if tokens:
                self.metrics['total_tokens'] += tokens
            cost = data.get('cost')
            if cost:
                self.metrics['total_cost_usd'] += cost
        elif event_type == 'salvage_attempted':
            self.metrics['turns_salvaged'] += 1
        elif event_type == 'lane_created':
            self.metrics['lane_count'] += 1
        elif event_type == 'lane_completed':
            tokens = data.get('total_tokens')
            if tokens:
                self.metrics['total_tokens'] = tokens
            cost = data.get('total_cost')
            if cost:
                self.metrics['total_cost_usd'] = cost
    
    def get_metrics(self) -> Dict[str, Any]:
        """Get current metrics snapshot"""
        success_rate = 0.0
        if self.metrics['turns_total'] > 0:
            success_rate = self.metrics['turns_succeeded'] / self.metrics['turns_total']
        
        return {
            **self.metrics,
            'success_rate': success_rate,
            'avg_turn_duration': (
                self.metrics['total_duration_seconds'] / self.metrics['turns_total']
                if self.metrics['turns_total'] > 0 else 0.0
            ),
        }
    
    def emit_turn_metrics(self, lane_id: str, turn_num: int, result) -> None:
        """Emit per-turn metrics"""
        turn_metrics = {
            'level': 'METRICS',
            'logger': 'omp_orchestrator',
            'timestamp': datetime.now(timezone.utc).isoformat(),
            'event_type': 'turn_metrics',
            'lane_id': lane_id,
            'turn': turn_num,
            'exit_code': result.exit_code,
            'duration_seconds': result.duration_seconds,
            'tokens_used': result.tokens_used,
            'cost_usd': result.cost_usd,
            'salvage_attempted': result.salvage_attempted,
        }
        turn_metrics = {k: v for k, v in turn_metrics.items() if v is not None}
        self.logger.info(json.dumps(turn_metrics))
    
    def get_lane_status(self, lane_id: str) -> Optional[Dict]:
        """Get status of a lane"""
        with self._lock:
            lane = self.lanes.get(lane_id)
        if lane:
            return lane.to_dict()
        return None
    
    def list_lanes(self) -> List[Dict]:
        """List all lanes"""
        with self._lock:
            return [lane.to_dict() for lane in self.lanes.values()]
    # --- Git Integration & Checkpointing ---
    
    def commit_lane_changes(self, lane: Lane, message: str, pathspecs: Optional[List[str]] = None) -> bool:
        """
        Commit lane changes with optional pathspec support.
        
        Args:
            lane: The lane to commit changes for
            message: Commit message
            pathspecs: Optional list of pathspecs (e.g., ['src/', 'tests/'])
            
        Returns:
            True if commit succeeded, False otherwise
        """
        try:
            # Ensure we're in the lane directory
            cwd = str(lane.lane_dir)
            
            # Check if git repo exists, init if not
            git_dir = lane.lane_dir / '.git'
            if not git_dir.exists():
                subprocess.run(['git', 'init'], cwd=cwd, check=True, capture_output=True)
                subprocess.run(['git', 'config', 'user.email', 'omp@orchestrator'], cwd=cwd, check=True, capture_output=True)
                subprocess.run(['git', 'config', 'user.name', 'OMP Orchestrator'], cwd=cwd, check=True, capture_output=True)
            
            # Add files
            if pathspecs:
                for pathspec in pathspecs:
                    subprocess.run(['git', 'add', pathspec], cwd=cwd, check=True, capture_output=True)
            else:
                subprocess.run(['git', 'add', '-A'], cwd=cwd, check=True, capture_output=True)
            
            # Check if there are changes to commit
            result = subprocess.run(['git', 'status', '--porcelain'], cwd=cwd, capture_output=True, text=True)
            if not result.stdout.strip():
                return True  # Nothing to commit
            
            # Commit
            subprocess.run(['git', 'commit', '-m', message], cwd=cwd, check=True, capture_output=True)
            
            self._log_conflict("lane_committed", {
                'lane_id': lane.lane_id,
                'message': message,
                'pathspecs': pathspecs
            })
            return True
            
        except subprocess.CalledProcessError as e:
            self._log_conflict("commit_failed", {
                'lane_id': lane.lane_id,
                'error': e.stderr.decode() if e.stderr else str(e)
            })
            return False
        except Exception as e:
            self._log_conflict("commit_error", {
                'lane_id': lane.lane_id,
                'error': str(e)
            })
            return False
    
    def create_checkpoint(self, lane: Lane, turn_num: int, tag: Optional[str] = None) -> Optional[str]:
        """
        Create a git checkpoint (tag) for turn recovery.
        
        Args:
            lane: The lane to checkpoint
            turn_num: Turn number for the checkpoint
            tag: Optional custom tag name
            
        Returns:
            Tag name if successful, None otherwise
        """
        if tag is None:
            tag = f"checkpoint-turn-{turn_num:02d}-{lane.lane_id[:8]}"
        
        try:
            cwd = str(lane.lane_dir)
            
            # Ensure git repo
            git_dir = lane.lane_dir / '.git'
            if not git_dir.exists():
                return None
            
            # Create annotated tag
            msg = f"Checkpoint: Turn {turn_num} of lane {lane.lane_id}"
            result = subprocess.run(
                ['git', 'tag', '-a', tag, '-m', msg],
                cwd=cwd,
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                self._log_conflict("checkpoint_created", {
                    'lane_id': lane.lane_id,
                    'turn': turn_num,
                    'tag': tag
                })
                return tag
            return None
            
        except Exception as e:
            self._log_conflict("checkpoint_error", {
                'lane_id': lane.lane_id,
                'turn': turn_num,
                'error': str(e)
            })
            return None
    
    def restore_checkpoint(self, lane: Lane, tag: str) -> bool:
        """
        Restore lane to a checkpoint tag.
        
        Args:
            lane: The lane to restore
            tag: Tag name to restore to
            
        Returns:
            True if restore succeeded, False otherwise
        """
        try:
            cwd = str(lane.lane_dir)
            
            # Verify tag exists
            result = subprocess.run(
                ['git', 'rev-parse', tag],
                cwd=cwd,
                capture_output=True,
                text=True
            )
            if result.returncode != 0:
                self._log_conflict("restore_failed", {
                    'lane_id': lane.lane_id,
                    'tag': tag,
                    'error': 'Tag not found'
                })
                return False
            
            # Hard reset to tag
            subprocess.run(
                ['git', 'reset', '--hard', tag],
                cwd=cwd,
                check=True,
                capture_output=True
            )
            
            self._log_conflict("checkpoint_restored", {
                'lane_id': lane.lane_id,
                'tag': tag
            })
            return True
            
        except subprocess.CalledProcessError as e:
            self._log_conflict("restore_failed", {
                'lane_id': lane.lane_id,
                'tag': tag,
                'error': e.stderr.decode() if e.stderr else str(e)
            })
            return False
        except Exception as e:
            self._log_conflict("restore_error", {
                'lane_id': lane.lane_id,
                'tag': tag,
                'error': str(e)
            })
            return False
    
    def list_checkpoints(self, lane: Lane) -> List[Dict]:
        """List all checkpoints for a lane"""
        try:
            cwd = str(lane.lane_dir)
            result = subprocess.run(
                ['git', 'tag', '-l', 'checkpoint-*', '--sort=-creatordate'],
                cwd=cwd,
                capture_output=True,
                text=True
            )
            if result.returncode != 0:
                return []
            
            checkpoints = []
            for line in result.stdout.strip().split('\n'):
                if line:
                    # Get tag info
                    info_result = subprocess.run(
                        ['git', 'tag', '-n1', line],
                        cwd=cwd,
                        capture_output=True,
                        text=True
                    )
                    checkpoints.append({
                        'tag': line,
                        'message': info_result.stdout.strip() if info_result.returncode == 0 else ''
                    })
            return checkpoints
            
        except Exception:
            return []

    # --- Task Registry Integration ---
    
    def get_task_info(self, task_id: str) -> Optional[Dict]:
        """Get task info from task_registry"""
        if not TASK_REGISTRY_AVAILABLE:
            return None
        try:
            path, fm = task_registry.get_task(task_id)
            if path:
                return {
                    'task_id': task_id,
                    'path': str(path),
                    'frontmatter': fm,
                    'subtasks': fm.get('subtasks', []),
                    'projects': fm.get('projects', []),
                    'assignees': fm.get('assignees', []),
                    'status': fm.get('status'),
                    'next_agent': fm.get('next_agent'),
                }
        except Exception:
            pass
        return None
    
    def get_tasks_by_status(self, status: str) -> List[Dict]:
        """Get all tasks with a specific status"""
        if not TASK_REGISTRY_AVAILABLE:
            return []
        try:
            tasks = task_registry._scan_tasks()
            return [
                {'task_id': tid, 'path': str(p), 'frontmatter': fm}
                for tid, (p, fm) in tasks.items()
                if fm.get('status') == status
            ]
        except Exception:
            return []
    
    def get_tasks_by_assignee(self, assignee: str) -> List[Dict]:
        """Get all tasks assigned to a specific agent"""
        if not TASK_REGISTRY_AVAILABLE:
            return []
        try:
            canonical = self._canonical_agent(assignee)
            tasks = task_registry._scan_tasks()
            return [
                {'task_id': tid, 'path': str(p), 'frontmatter': fm}
                for tid, (p, fm) in tasks.items()
                if canonical in fm.get('assignees', [])
            ]
        except Exception:
            return []
    
    def _canonical_agent(self, name: str) -> str:
        """Use message board's canonical_agent if available, else basic normalization"""
        if MESSAGE_BOARD_AVAILABLE:
            try:
                import importlib.util
                spec = importlib.util.spec_from_file_location(
                    'agent_message_board',
                    '/home/amti/AiResearch/agent-memory/Active/scripts/agent-message-board.py'
                )
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
                return module.canonical_agent(name)
            except Exception:
                pass
        return name.strip().title()

    # --- Message Board Integration ---
    
    def post_message(self, to_agent: str, thread: str, content: str, 
                     priority: str = 'normal', from_agent: str = 'omp') -> Optional[str]:
        """Post a message to the message board"""
        if not MESSAGE_BOARD_AVAILABLE:
            return None
        try:
            import importlib.util
            spec = importlib.util.spec_from_file_location(
                'agent_message_board',
                '/home/amti/AiResearch/agent-memory/Active/scripts/agent-message-board.py'
            )
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            
            # Use canonical agent names
            to_canonical = module.canonical_agent(to_agent)
            from_canonical = module.canonical_agent(from_agent)
            thread_canonical = module.canonical_thread(thread)
            
            return module.send_message(
                from_agent=from_canonical,
                to_agent=to_canonical,
                content=content,
                thread=thread_canonical,
                priority=priority
            )
        except Exception as e:
            self._log_conflict('message_post_failed', {
                'to_agent': to_agent,
                'thread': thread,
                'error': str(e)
            })
            return None
    
    def get_messages_for_agent(self, agent: str, hours: int = 1) -> List[Dict]:
        """Get messages for an agent from the last N hours"""
        if not MESSAGE_BOARD_AVAILABLE:
            return []
        try:
            import importlib.util
            import time
            import sqlite3
            
            spec = importlib.util.spec_from_file_location(
                'agent_message_board',
                '/home/amti/AiResearch/agent-memory/Active/scripts/agent-message-board.py'
            )
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            
            canonical = module.canonical_agent(agent)
            db_path = Path('/home/amti/AiResearch/TaskNotes/Messages/messages.db')
            
            with sqlite3.connect(f'file:{db_path}?mode=ro', uri=True) as conn:
                cursor = conn.cursor()
                cursor.execute(
                    'SELECT * FROM messages WHERE to_agent = ? AND created_at > ? ORDER BY created_at DESC',
                    (canonical, time.time() - hours * 3600)
                )
                rows = cursor.fetchall()
                return [dict(zip([col[0] for col in cursor.description], row)) for row in rows]
        except Exception:
            return []
    
    def notify_agent(self, agent: str, task_id: str, message: str, priority: str = 'normal') -> Optional[str]:
        """Convenience method to notify an agent about a task"""
        thread = task_id  # canonical_thread strips 'task-' prefix
        return self.post_message(
            to_agent=agent,
            thread=thread,
            content=f'[Task: {task_id}] {message}',
            priority=priority,
            from_agent='omp'
        )


# Convenience function for quick lane creation
def quick_lane(goal: str, provider: str, model: str, 
               num_turns: int = 3, **kwargs) -> Lane:
    """Create and run a lane in one call"""
    orchestrator = OMPOrchestrator()
    return orchestrator.run_full_lane(goal, provider, model, num_turns, **kwargs)


if __name__ == '__main__':
    # Demo / test
    import argparse
    
    parser = argparse.ArgumentParser(description='OMP Orchestrator')
    parser.add_argument('--goal', required=True, help='Goal for the lane')
    parser.add_argument('--provider', required=True, help='Provider name (e.g., openrouter)')
    parser.add_argument('--model', required=True, help='Model ID (e.g., anthropic/claude-3.5-sonnet)')
    parser.add_argument('--turns', type=int, default=3, help='Number of turns')
    parser.add_argument('--lane-dir', help='Lane directory')
    
    args = parser.parse_args()
    
    orchestrator = OMPOrchestrator()
    lane = orchestrator.run_full_lane(
        args.goal, args.provider, args.model, args.turns, 
        Path(args.lane_dir) if args.lane_dir else None
    )
    
    print(f"Lane {lane.lane_id} completed with status: {lane.status}")
    accounting = orchestrator.account_tokens(lane)
    print(f"Tokens: {accounting['total_tokens']}, Cost: ${accounting['total_cost_usd']:.4f}")