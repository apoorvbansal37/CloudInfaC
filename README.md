# CloudInfaC

**CloudInfaC** is a declarative Infrastructure-as-Code (IaC) CLI engine written in Python. It allows developers to define cloud and local infrastructure using simple YAML configuration files and automatically provisions or tears down resources using Terraform.

---

## Key Features

- **Declarative Configuration**: Define infrastructure requirements in readable YAML files (`cloudinfac.yaml`).
- **Pydantic Validation**: Strong data typing and schema validation for project configurations.
- **Multi-Provider Support**: Seamlessly route deployments to different providers:
  - **Local Docker**: Provision and manage local Docker containers.
  - **AWS EC2**: Spin up and configure AWS Virtual Machines.
- **Terraform Engine Core**: Wrapper around Terraform execution (`init`, `plan`, `apply`, `destroy`, `output`) managing state and template variables dynamically.
- **Project State Isolation**: Dedicated state files per project in `states/<project_name>/`.
- **Local Dockerfile Build Engine**: Support for building custom Docker images from local Dockerfiles (`build: ./app`).
- **Secrets & .env Support**: Automatic parsing and merging of `.env` secret files.
- **Typer CLI**: Command-line interface installed as a standalone `cloudinfac` command.

---

## Project Structure

```text
cloudInfac/
├── cli/
│   └── parser.py            # Typer CLI commands (init, plan, deploy, status, destroy)
├── cloud/
│   └── terraform_engine.py  # Python-Terraform integration wrapper
├── models/
│   └── config.py            # Pydantic configuration schemas & loaders
├── templates/
│   ├── aws/
│   │   └── main.tf          # Terraform template for AWS EC2 instances
│   └── docker/
│       └── main.tf          # Terraform template for Docker containers
├── tests/
│   ├── test_config.py       # Unit tests for schema validation and config loading
│   ├── test_engine.py       # Unit tests for terraform engine and state isolation
│   └── test_parser.py       # Unit tests for CLI variable mapping and .env loading
├── cloudinfac.yaml          # Sample configuration for Docker deployment
├── cloudinfac-aws.yaml      # Sample configuration for AWS deployment
├── pyproject.toml           # Package configuration & console script definition
└── MANIFEST.in              # Package data inclusions
```

---

## Prerequisites

- **Python**: 3.10+
- **Terraform**: Installed and added to system PATH (or local binary in working directory).
- **Docker Desktop** (for Docker deployments).
- **AWS CLI / Credentials** (configured for AWS deployments).

---

## Installation & Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/apoorvbansal37/CloudInfaC.git
   cd CloudInfaC
   ```

2. **Create and activate a virtual environment:**
   ```bash
   python -m venv .venv
   # On Windows PowerShell:
   .\.venv\Scripts\Activate.ps1
   # On Linux/macOS:
   source .venv/bin/activate
   ```

3. **Install package in editable mode:**
   ```bash
   pip install -e .
   ```

---

## How You Can Use It Anytime

Whenever you want to use CloudInfaC in any directory:

1. **Activate your environment:**
   ```powershell
   .\.venv\Scripts\activate
   ```

2. **Run commands using cloudinfac:**
   ```powershell
   cloudinfac init     # Generate cloudinfac.yaml
   cloudinfac plan     # Preview dry-run
   cloudinfac deploy   # Provision resources
   cloudinfac status   # Inspect running resources
   cloudinfac destroy  # Teardown infrastructure
   ```

---

## Usage

### 1. Initialize Configuration
Generate a default `cloudinfac.yaml` file:
```bash
cloudinfac init
```

### 2. Preview Execution Plan (Dry-Run)
Preview changes before deploying:
```bash
cloudinfac plan
cloudinfac plan cloudinfac-aws.yaml
```

### 3. Deploy Infrastructure
Deploy resources using a configuration file (defaults to `cloudinfac.yaml` if omitted):
```bash
# Deploy Docker container
cloudinfac deploy

# Deploy AWS infrastructure
cloudinfac deploy cloudinfac-aws.yaml
```

### 4. Check Resource Status & Outputs
Query active infrastructure status and exported resource attributes (container IDs, IP addresses, ports):
```bash
cloudinfac status
cloudinfac status cloudinfac-aws.yaml
```

### 5. Destroy Infrastructure
Tear down deployed infrastructure:
```bash
# Destroy Docker container
cloudinfac destroy

# Destroy AWS infrastructure
cloudinfac destroy cloudinfac-aws.yaml
```

### 6. Run Test Suite
Run automated unit tests with Pytest:
```bash
pytest -v
```

---

## Configuration File Examples

### Docker Configuration (`cloudinfac.yaml`)
```yaml
project_name: my-cloud-app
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
```

### AWS EC2 Configuration (`cloudinfac-aws.yaml`)
```yaml
project_name: my-aws-app
provider: aws
service:
  name: web-server-ec2
  image: ami-0c7217cdde317cfec
  port: 80
  region: us-east-1
  instance_type: t2.micro
  key_name: my-ec2-keypair
  allowed_ports:
    - 22
    - 80
    - 443
```

---

## License

This project is licensed under the MIT License.
