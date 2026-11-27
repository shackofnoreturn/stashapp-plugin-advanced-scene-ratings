import json
import pathlib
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
        deploy_script = deploy_task["args"][1]
        self.assertIn("scp", deploy_script)
        self.assertIn("unzip -o", deploy_script)
        self.assertIn("mkdir -p", deploy_script)
        self.assertIn("advancedRating", deploy_script)
        self.assertIn("rm", deploy_script)
        self.assertIn("_site/stashAppAdvancedRating.zip", deploy_script)
        self.assertIn("${input:remotePath}", deploy_script)

    def test_deploy_inputs_do_not_collect_passwords(self):
        input_ids = {task_input["id"] for task_input in self.tasks["inputs"]}
        self.assertEqual(input_ids, {"remoteHost", "remoteUser", "remotePath"})


if __name__ == "__main__":
    unittest.main()
