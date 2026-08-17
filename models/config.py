from pydantic import BaseModel
from pathlib import Path
import yaml
from typing import Optional, Dict, List

class ServiceConfig(BaseModel):
    name: str
    image: str
    build: Optional[str] = None
    env_file: Optional[str] = None
    port: int = 8080
    env: Optional[Dict[str, str]] = None
    volumes: Optional[List[str]] = None
    region: Optional[str] = "us-east-1"
    instance_type: Optional[str] = "t2.micro"
    key_name: Optional[str] = None
    allowed_ports: Optional[List[int]] = [22, 80, 443]


class InfraConfig(BaseModel):
    project_name: str
    provider: str
    service: ServiceConfig


def load_config(file_path: str = "cloudinfac.yaml"):
    path_obj = Path(file_path)
    if not path_obj.is_file():
        raise FileNotFoundError(f"Config file '{file_path}' was not found.")

    with open(file_path, "r") as file:
        config_data = yaml.safe_load(file)
    return InfraConfig(**config_data)


if __name__ == "__main__":
    print("This is config file")
