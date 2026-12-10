#!/usr/bin/env python3
"""
Integration tests for OMP Orchestrator
"""
import sys
import subprocess
import tempfile
import shutil
from pathlib import Path

sys.path.insert(0, '/home/amti/AiResearch/agent-memory/Active/scripts')

from omp_orchestrator import OMPOrchestrator, Lane, TurnResult


def test_orchestrator_creation():
    """Test orchestrator can be created"""
    orch = OMPOrchestrator()
    assert orch is not None
    assert orch.base_dir is not None
    print("✓ Orchestrator creation")


def test_lane_creation():
    """Test lane creation and scaffolding"""
    orch = OMPOrchestrator()
    
    with tempfile.TemporaryDirectory() as tmpdir:
        lane = orch.create_lane(
            goal="Test goal",
            provider="openrouter",
            model="anthropic/claude-3.5-sonnet",
            lane_dir=Path(tmpdir) / "test_lane"
        )
        
        assert lane.lane_id is not None
        assert lane.lane_dir.exists()
        assert (lane.lane_dir / '.omp' / 'AGENTS.md').exists()
        assert (lane.lane_dir / '.omp' / 'RULES.md').exists()
        assert (lane.lane_dir / '.omp' / 'config.yml').exists()
        assert (lane.lane_dir / 'prompts' / 'turns').exists()
        assert (lane.lane_dir / 'build').exists()
        assert (lane.lane_dir / 'src').exists()
        assert (lane.lane_dir / 'tests').exists()
        assert (lane.lane_dir / 'ref').exists()
        
    print("✓ Lane creation and scaffolding")


def test_goal_decomposition():
    """Test goal decomposition creates turn prompts"""
    orch = OMPOrchestrator()
    
    with tempfile.TemporaryDirectory() as tmpdir:
        lane = orch.create_lane(
            goal="Test goal",
            provider="openrouter",
            model="anthropic/claude-3.5-sonnet",
            lane_dir=Path(tmpdir) / "test_lane"
        )
        
        prompts = orch.decompose_goal(lane, num_turns=3)
        
        assert len(prompts) == 3
        for i, prompt_path in enumerate(prompts):
            assert Path(prompt_path).exists()
            content = Path(prompt_path).read_text()
            assert f"Turn {i+1} of 3" in content
            assert "Acceptance Criteria" in content
            
    print("✓ Goal decomposition")


def test_build_launch_command():
    """Test launch command building"""
    orch = OMPOrchestrator()
    
    with tempfile.TemporaryDirectory() as tmpdir:
        lane = orch.create_lane(
            goal="Test goal",
            provider="openrouter",
            model="anthropic/claude-3.5-sonnet",
            lane_dir=Path(tmpdir) / "test_lane"
        )
        orch.decompose_goal(lane, num_turns=1)
        
        cmd, log_file = orch._build_launch_command(lane, 1)
        
        assert isinstance(cmd, list)
        assert cmd[0] == 'omp'
        assert '-p' in cmd
        assert '--model' in cmd
        assert '--approval-mode' in cmd
        assert 'yolo' in cmd
        assert '--max-time' in cmd
        assert '4800' in cmd
        assert any('@' in arg for arg in cmd)  # prompt file
        
    print("✓ Build launch command")

def test_build_launch_command_local_model():
    """Test _build_launch_command routes local through effort proxy, openrouter direct"""
    orch = OMPOrchestrator()

    with tempfile.TemporaryDirectory() as tmpdir:
        lane = orch.create_lane(
            goal="Test goal",
            provider="local",
            model="qwen2.5-coder",
            lane_dir=Path(tmpdir) / "test_lane"
        )
        orch.decompose_goal(lane, num_turns=1)

        cmd, log_file = orch._build_launch_command(lane, 1)

        assert isinstance(cmd, list)
        assert '--model' in cmd
        model_idx = cmd.index('--model')
        assert cmd[model_idx + 1] == 'local/qwen2.5-coder'

        # Openrouter should use direct provider string, not local proxy
        lane_or = orch.create_lane(
            goal="Test goal",
            provider="openrouter",
            model="anthropic/claude-3.5-sonnet",
            lane_dir=Path(tmpdir) / "test_lane_or"
        )
        orch.decompose_goal(lane_or, num_turns=1)

        cmd_or, _ = orch._build_launch_command(lane_or, 1)
        model_idx_or = cmd_or.index('--model')
        assert cmd_or[model_idx_or + 1] == 'openrouter/anthropic/claude-3.5-sonnet'

    print("✓ Build launch command local model")



def test_check_criterion_file_existence():
    """Test _check_criterion for file existence"""
    orch = OMPOrchestrator()
    
    with tempfile.TemporaryDirectory() as tmpdir:
        lane = orch.create_lane(
            goal="Test goal",
            provider="openrouter",
            model="anthropic/claude-3.5-sonnet",
            lane_dir=Path(tmpdir) / "test_lane"
        )
        
        # Create a source file
        (lane.lane_dir / 'src' / 'test.py').write_text("print('hello')")
        
        # Test file existence check
        result = orch._check_criterion(lane, "file src/test.py exists")
        assert result is True
        
        # Test non-existent file
        result = orch._check_criterion(lane, "file src/nonexistent.py exists")
        assert result is False
        
    print("✓ Check criterion file existence")


def test_check_criterion_syntax():
    """Test _check_criterion for Python syntax"""
    orch = OMPOrchestrator()
    
    with tempfile.TemporaryDirectory() as tmpdir:
        lane = orch.create_lane(
            goal="Test goal",
            provider="openrouter",
            model="anthropic/claude-3.5-sonnet",
            lane_dir=Path(tmpdir) / "test_lane"
        )
        
        # Create valid Python file
        (lane.lane_dir / 'src' / 'valid.py').write_text("def foo():\n    return 42\n")
        
        result = orch._check_criterion(lane, "syntax valid")
        assert result is True
        
        # Create invalid Python file
        (lane.lane_dir / 'src' / 'invalid.py').write_text("def foo(\n    return 42\n")
        
        result = orch._check_criterion(lane, "syntax valid")
        assert result is False
        
    print("✓ Check criterion syntax")


def test_check_criterion_imports():
    """Test _check_criterion for imports"""
    orch = OMPOrchestrator()
    
    with tempfile.TemporaryDirectory() as tmpdir:
        lane = orch.create_lane(
            goal="Test goal",
            provider="openrouter",
            model="anthropic/claude-3.5-sonnet",
            lane_dir=Path(tmpdir) / "test_lane"
        )
        
        # Create importable module
        (lane.lane_dir / 'src' / 'mymodule.py').write_text("def hello():\n    return 'world'\n")
        
        result = orch._check_criterion(lane, "imports work")
        assert result is True
        
    print("✓ Check criterion imports")


def test_check_criterion_api_signature():
    """Test _check_criterion for API signatures"""
    orch = OMPOrchestrator()
    
    with tempfile.TemporaryDirectory() as tmpdir:
        lane = orch.create_lane(
            goal="Test goal",
            provider="openrouter",
            model="anthropic/claude-3.5-sonnet",
            lane_dir=Path(tmpdir) / "test_lane"
        )
        
        # Create file with function and class
        (lane.lane_dir / 'src' / 'api.py').write_text("""
def my_function():
    return 42

class MyClass:
    def method(self):
        pass
""")
        
        result = orch._check_criterion(lane, "function my_function exists")
        assert result is True
        
        result = orch._check_criterion(lane, "class MyClass exists")
        assert result is True
        
        result = orch._check_criterion(lane, "function nonexistent exists")
        assert result is False
        
    print("✓ Check criterion API signature")


def test_provider_config():
    """Test provider configuration"""
    orch = OMPOrchestrator()
    
    # Add a provider
    orch.add_provider("test_local", "http://127.0.0.1:8080/v1", "openai-completions", "")
    
    provider = orch.get_provider("test_local")
    assert provider is not None
    assert provider['baseUrl'] == "http://127.0.0.1:8080/v1"
    assert provider['api'] == "openai-completions"
    
    print("✓ Provider configuration")


def test_effort_proxy_methods():
    """Test effort proxy methods exist"""
    orch = OMPOrchestrator()
    
    assert hasattr(orch, 'launch_effort_proxy')
    assert hasattr(orch, 'stop_effort_proxy')
    assert hasattr(orch, 'is_effort_proxy_running')
    assert hasattr(orch, '_should_use_effort_proxy')
    assert hasattr(orch, 'effort_proxy_process')
    assert hasattr(orch, 'effort_proxy_port')
    
    print("✓ Effort proxy methods")


def test_parallel_lanes_method():
    """Test run_parallel_lanes method exists"""
    orch = OMPOrchestrator()
    
    assert hasattr(orch, 'run_parallel_lanes')
    assert hasattr(orch, 'check_lane_spend_gate')
    
    print("✓ Parallel lanes method")


def test_git_integration_methods():
    """Test git integration methods exist"""
    orch = OMPOrchestrator()
    
    assert hasattr(orch, 'commit_lane_changes')
    assert hasattr(orch, 'create_checkpoint')
    assert hasattr(orch, 'restore_checkpoint')
    assert hasattr(orch, 'list_checkpoints')
    
    print("✓ Git integration methods")

def test_git_commit_lane_changes():
    """Test commit_lane_changes creates a git commit"""
    orch = OMPOrchestrator()

    with tempfile.TemporaryDirectory() as tmpdir:
        lane = orch.create_lane(
            goal="Test goal",
            provider="openrouter",
            model="anthropic/claude-3.5-sonnet",
            lane_dir=Path(tmpdir) / "test_lane"
        )

        # Modify a source file in the lane
        src_file = lane.lane_dir / 'src' / 'test.py'
        src_file.parent.mkdir(parents=True, exist_ok=True)
        src_file.write_text("print('hello')\n")

        result = orch.commit_lane_changes(lane, "Add test file")
        assert result is True

        # Verify commit exists
        commit_result = subprocess.run(
            ['git', 'log', '--oneline', '-1'],
            cwd=str(lane.lane_dir),
            capture_output=True, text=True
        )
        assert commit_result.returncode == 0
        assert 'Add test file' in commit_result.stdout

    print("✓ Git commit lane changes")


def test_git_create_restore_checkpoint():
    """Test create_checkpoint and restore_checkpoint round-trip"""
    orch = OMPOrchestrator()

    with tempfile.TemporaryDirectory() as tmpdir:
        lane = orch.create_lane(
            goal="Test goal",
            provider="openrouter",
            model="anthropic/claude-3.5-sonnet",
            lane_dir=Path(tmpdir) / "test_lane"
        )

        # Need a git repo first: commit something to create .git
        src_file = lane.lane_dir / 'src' / 'test.py'
        src_file.parent.mkdir(parents=True, exist_ok=True)
        src_file.write_text("version 1\n")
        orch.commit_lane_changes(lane, "Initial commit")

        # Create checkpoint
        tag = orch.create_checkpoint(lane, turn_num=1)
        assert tag is not None

        # Modify file again
        src_file.write_text("version 2\n")

        # Restore checkpoint
        result = orch.restore_checkpoint(lane, tag)
        assert result is True

        # Verify content restored
        assert src_file.read_text() == "version 1\n"

    print("✓ Git create/restore checkpoint")


def test_git_list_checkpoints():
    """Test list_checkpoints returns created checkpoints"""
    orch = OMPOrchestrator()

    with tempfile.TemporaryDirectory() as tmpdir:
        lane = orch.create_lane(
            goal="Test goal",
            provider="openrouter",
            model="anthropic/claude-3.5-sonnet",
            lane_dir=Path(tmpdir) / "test_lane"
        )

        src_file = lane.lane_dir / 'src' / 'test.py'
        src_file.parent.mkdir(parents=True, exist_ok=True)
        src_file.write_text("v1\n")
        orch.commit_lane_changes(lane, "Initial commit")

        tag = orch.create_checkpoint(lane, turn_num=1)
        assert tag is not None

        checkpoints = orch.list_checkpoints(lane)
        assert len(checkpoints) >= 1
        assert checkpoints[0]['tag'] == tag

    print("✓ Git list checkpoints")


def test_spend_gate():
    """Test spend gate checking"""
    orch = OMPOrchestrator()
    
    # Local model should pass
    can_launch, msg = orch.check_spend_gate("local", 0.10)
    assert can_launch is True
    
    print("✓ Spend gate")


if __name__ == '__main__':
    tests = [
        test_orchestrator_creation,
        test_lane_creation,
        test_goal_decomposition,
        test_build_launch_command,
        test_build_launch_command_local_model,
        test_check_criterion_file_existence,
        test_check_criterion_syntax,
        test_check_criterion_imports,
        test_check_criterion_api_signature,
        test_provider_config,
        test_effort_proxy_methods,
        test_parallel_lanes_method,
        test_git_integration_methods,
        test_git_commit_lane_changes,
        test_git_create_restore_checkpoint,
        test_git_list_checkpoints,
        test_spend_gate,
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            test()
            passed += 1
        except Exception as e:
            print(f"✗ {test.__name__}: {e}")
            failed += 1
    
    print(f"\n=== Results: {passed} passed, {failed} failed ===")
    
    if failed > 0:
        sys.exit(1)