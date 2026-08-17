import typer 
from pathlib import Path
from models.config import load_config
from cloud.terraform_engine import TerraformEngine

app = typer.Typer(help="CloudInfaC CLI Engine")


def _load_env_file(env_file_path: str) -> dict:
    """Parses a .env file into a dictionary of key-value pairs."""
    env_vars = {}
    path = Path(env_file_path)
    if path.is_file():
        for line in path.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, val = line.split("=", 1)
                env_vars[key.strip()] = val.strip("'\"")
    return env_vars


def _get_vars_and_engine(config_file: str):
    config = load_config(config_file)

    if config.provider == "docker":
        # Load environment variables from .env file if specified or if .env exists
        merged_env = {}
        target_env_file = config.service.env_file or (".env" if Path(".env").is_file() else None)
        if target_env_file:
            merged_env.update(_load_env_file(target_env_file))

        # Merge explicit env dictionary from YAML (overrides .env file values)
        if config.service.env:
            merged_env.update(config.service.env)

        # Format env dictionary into list of "KEY=VALUE" strings
        env_list = [f"{k}={v}" for k, v in merged_env.items()]

        # Format volume strings "host_path:container_path" into objects
        vol_list = []
        for vol in (config.service.volumes or []):
            if ":" in vol:
                parts = vol.split(":", 1)
                abs_host_path = str(Path(parts[0]).resolve())
                vol_list.append({"host_path": abs_host_path, "container_path": parts[1]})

        # Resolve build path if specified
        build_path = ""
        if config.service.build:
            build_path = str(Path(config.service.build).resolve())

        vars_dict = {
            "container_name": config.service.name,
            "image_name": config.service.image,
            "build_path": build_path,
            "external_port": config.service.port,
            "internal_port": 80,
            "env_vars": env_list,
            "volumes": vol_list
        }
    elif config.provider == "aws":
        vars_dict = {
            "instance_name": config.service.name,
            "aws_region": config.service.region,
            "instance_type": config.service.instance_type,
            "key_name": config.service.key_name or "",
            "allowed_ports": config.service.allowed_ports or [22, 80, 443]
        }
    else:
        raise ValueError(f"Unsupported provider: {config.provider}")

    engine = TerraformEngine(
        working_dir=f"templates/{config.provider}",
        project_name=config.project_name
    )
    return vars_dict, engine


@app.command() 
def init():
    config_path = Path("cloudinfac.yaml")
    
    if config_path.is_file():
        print("Warning: cloudinfac.yaml already exists.")
        return 

    default_yaml = """project_name: my-cloud-app
provider: docker
service:
  name: web-service
  image: nginx:alpine
  port: 8080
  env_file: .env
  env:
    APP_ENV: production
    DEBUG: "false"
  volumes:
    - "./data:/usr/share/nginx/html"
"""
    config_path.write_text(default_yaml)
    print("Successfully initialized cloudinfac.yaml!")


@app.command()
def plan(config_file: str = typer.Argument("cloudinfac.yaml")):
    vars_dict, engine = _get_vars_and_engine(config_file)
    engine.init_terraform()
    engine.plan(vars_dict)


@app.command()
def deploy(config_file: str = typer.Argument("cloudinfac.yaml")):
    vars_dict, engine = _get_vars_and_engine(config_file)
    engine.init_terraform()
    engine.deploy(vars_dict)


@app.command()
def status(config_file: str = typer.Argument("cloudinfac.yaml")):
    vars_dict, engine = _get_vars_and_engine(config_file)
    engine.get_output()


@app.command()
def destroy(config_file: str = typer.Argument("cloudinfac.yaml")):
    vars_dict, engine = _get_vars_and_engine(config_file)
    engine.destroy(vars_dict)
