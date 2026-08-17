from python_terraform import Terraform, IsNotFlagged, IsFlagged
from pathlib import Path 

class TerraformEngine:
    def __init__(self, working_dir: str = "templates", project_name: str = None):
        self.working_dir = working_dir
        self.project_name = project_name
        self.tf = Terraform(working_dir=working_dir)

        # Set dedicated state directory per project if project_name is provided
        if project_name:
            self.state_dir = Path("states") / project_name
            self.state_dir.mkdir(parents=True, exist_ok=True)
            self.state_file = str((self.state_dir / "terraform.tfstate").resolve())
        else:
            self.state_file = None

    def _get_state_args(self) -> dict:
        """Returns kwargs dict for terraform commands specifying the state file path."""
        if self.state_file:
            return {"state": self.state_file}
        return {}

    def init_terraform(self):
        return_code, stdout, stderr = self.tf.init()
        if return_code != 0:
            raise RuntimeError(f"An error occurred during terraform init: {stderr}")

    def plan(self, variables: dict):
        kwargs = {"var": variables}
        kwargs.update(self._get_state_args())
        return_code, stdout, stderr = self.tf.plan(**kwargs)
        if return_code != 0 and return_code != 2:
            raise RuntimeError(f"Failed to generate execution plan: {stderr}")
        print("\n--- Execution Plan ---")
        print(stdout)
        return stdout

    def deploy(self, variables: dict):
        kwargs = {"skip_plan": True, "var": variables}
        kwargs.update(self._get_state_args())
        if self.state_file:
            kwargs["state_out"] = self.state_file
        return_code, stdout, stderr = self.tf.apply(**kwargs)

        if return_code != 0:
            raise RuntimeError(f"Failed to deploy infrastructure: {stderr}")
        
        print("Infrastructure deployed successfully!")

    def destroy(self, variables: dict):
        kwargs = {"force": IsNotFlagged, "auto_approve": IsFlagged, "var": variables}
        kwargs.update(self._get_state_args())
        return_code, stdout, stderr = self.tf.destroy(**kwargs)
        
        if return_code != 0:
            raise RuntimeError(f"Failed to destroy infrastructure: {stderr}")
            
        print("Infrastructure destroyed successfully!")

    def get_output(self):
        args = ["output"]
        if self.state_file:
            args.extend(["-state", self.state_file])
        return_code, stdout, stderr = self.tf.cmd(*args)
        if return_code != 0:
            print("No active deployed infrastructure found or no outputs defined.")
            return
        print("\n--- Infrastructure Status / Outputs ---")
        print(stdout)
