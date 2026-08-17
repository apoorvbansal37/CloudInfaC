import pytest
from pathlib import Path
from cli.parser import _get_vars_and_engine


def test_get_vars_and_engine_docker(tmp_path):
    config_file = tmp_path / "cloudinfac.yaml"
    config_file.write_text("""
project_name: parser-test-app
provider: docker
service:
  name: web-app
  image: nginx:alpine
  port: 8080
  env:
    SECRET_KEY: mysecret
  volumes:
    - "./data:/data"
""")

    vars_dict, engine = _get_vars_and_engine(str(config_file))
    assert vars_dict["container_name"] == "web-app"
    assert vars_dict["image_name"] == "nginx:alpine"
    assert vars_dict["external_port"] == 8080
    assert vars_dict["env_vars"] == ["SECRET_KEY=mysecret"]
    assert len(vars_dict["volumes"]) == 1
    assert vars_dict["volumes"][0]["container_path"] == "/data"
    assert engine.project_name == "parser-test-app"


def test_get_vars_and_engine_aws(tmp_path):
    config_file = tmp_path / "cloudinfac-aws.yaml"
    config_file.write_text("""
project_name: parser-aws-app
provider: aws
service:
  name: aws-app
  image: ami-12345
  port: 80
  key_name: demo-key
""")

    vars_dict, engine = _get_vars_and_engine(str(config_file))
    assert vars_dict["instance_name"] == "aws-app"
    assert vars_dict["key_name"] == "demo-key"
    assert vars_dict["allowed_ports"] == [22, 80, 443]
    assert engine.project_name == "parser-aws-app"


def test_unsupported_provider_raises_error(tmp_path):
    config_file = tmp_path / "invalid.yaml"
    config_file.write_text("""
project_name: invalid-app
provider: azure
service:
  name: azure-app
  image: ubuntu
""")

    with pytest.raises(ValueError, match="Unsupported provider: azure"):
        _get_vars_and_engine(str(config_file))

def test_get_vars_and_engine_env_file_loading(tmp_path):
    env_file = tmp_path / ".env.secret"
    env_file.write_text("""
DATABASE_URL=postgres://user:pass@localhost:5432/db
API_KEY="secret_key_123"
""")

    config_file = tmp_path / "cloudinfac.yaml"
    config_file.write_text(f"""
project_name: env-test-app
provider: docker
service:
  name: web-app
  image: nginx:alpine
  port: 8080
  env_file: {env_file.name}
  env:
    APP_ENV: staging
""")

    import os
    orig_cwd = os.getcwd()
    try:
        os.chdir(tmp_path)
        vars_dict, engine = _get_vars_and_engine(str(config_file))
        assert "DATABASE_URL=postgres://user:pass@localhost:5432/db" in vars_dict["env_vars"]
        assert 'API_KEY=secret_key_123' in vars_dict["env_vars"]
        assert "APP_ENV=staging" in vars_dict["env_vars"]
    finally:
        os.chdir(orig_cwd)

