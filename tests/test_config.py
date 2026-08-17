import pytest
from pathlib import Path
from models.config import load_config, InfraConfig, ServiceConfig


def test_load_valid_docker_config(tmp_path):
    config_file = tmp_path / "cloudinfac.yaml"
    config_content = """
project_name: test-docker-app
provider: docker
service:
  name: test-web
  image: nginx:alpine
  port: 8080
  build: ./app
  env:
    APP_ENV: testing
  volumes:
    - "./data:/app/data"
"""
    config_file.write_text(config_content)

    config = load_config(str(config_file))
    assert isinstance(config, InfraConfig)
    assert config.project_name == "test-docker-app"
    assert config.provider == "docker"
    assert config.service.name == "test-web"
    assert config.service.image == "nginx:alpine"
    assert config.service.port == 8080
    assert config.service.build == "./app"
    assert config.service.env == {"APP_ENV": "testing"}
    assert config.service.volumes == ["./data:/app/data"]


def test_load_valid_aws_config(tmp_path):
    config_file = tmp_path / "cloudinfac-aws.yaml"
    config_content = """
project_name: test-aws-app
provider: aws
service:
  name: test-ec2
  image: ami-123456
  port: 80
  region: us-west-2
  instance_type: t2.micro
  key_name: test-ssh-key
  allowed_ports:
    - 22
    - 80
"""
    config_file.write_text(config_content)

    config = load_config(str(config_file))
    assert config.project_name == "test-aws-app"
    assert config.provider == "aws"
    assert config.service.region == "us-west-2"
    assert config.service.key_name == "test-ssh-key"
    assert config.service.allowed_ports == [22, 80]


def test_missing_config_file_raises_error():
    with pytest.raises(FileNotFoundError):
        load_config("non_existent_file.yaml")
