from pathlib import Path
from cloud.terraform_engine import TerraformEngine


def test_terraform_engine_state_dir_creation():
    engine = TerraformEngine(working_dir="templates/docker", project_name="my-unit-test-proj")
    assert engine.project_name == "my-unit-test-proj"
    assert engine.state_file is not None
    assert "states" in engine.state_file
    assert "my-unit-test-proj" in engine.state_file
    assert Path(engine.state_dir).exists()


def test_terraform_engine_no_project_name():
    engine = TerraformEngine(working_dir="templates/docker")
    assert engine.project_name is None
    assert engine.state_file is None
    assert engine._get_state_args() == {}
