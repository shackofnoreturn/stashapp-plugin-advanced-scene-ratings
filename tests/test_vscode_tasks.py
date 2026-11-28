import json
import pathlib
import re
import unittest


TASKS_PATH = pathlib.Path(__file__).parents[1] / ".vscode" / "tasks.json"


class VSCodeTasksTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with TASKS_PATH.open(encoding="utf-8") as tasks_file:
            cls.tasks = json.load(tasks_file)

    def test_build_task_uses_repository_build_script(self):
        build_task = next(task for task in self.tasks["tasks"] if task["label"] == "Build plugin")
        self.assertEqual(build_task["command"], "bash")
        self.assertEqual(build_task["args"], ["${workspaceFolder}/build_site.sh"])

    def test_deploy_task_builds_uploads_extracts_and_cleans_zip(self):
        deploy_task = next(task for task in self.tasks["tasks"] if task["label"] == "Deploy plugin over SSH")
        self.assertEqual(deploy_task["dependsOn"], "Build plugin")
        self.assertEqual(deploy_task["command"], "bash")
        self.assertEqual(deploy_task["args"][0], "${workspaceFolder}/scripts/deploy_plugin.sh")
        self.assertEqual(len(deploy_task["args"]), 5)

    def test_deploy_script_uses_one_ssh_session_and_python_extraction(self):
        script_path = TASKS_PATH.parents[1] / "scripts" / "deploy_plugin.sh"
        script = script_path.read_text(encoding="utf-8")
        self.assertEqual(len(re.findall(r"\bssh\b", script)), 1)
        self.assertNotIn("scp", script)
        self.assertNotIn("unzip", script)
        self.assertIn("zipfile.ZipFile", script)
        self.assertIn("python3", script)

    def test_deploy_inputs_do_not_collect_passwords(self):
        input_ids = {task_input["id"] for task_input in self.tasks["inputs"]}
        self.assertEqual(input_ids, {"remoteHost", "remoteUser", "remotePath"})


if __name__ == "__main__":
    unittest.main()
