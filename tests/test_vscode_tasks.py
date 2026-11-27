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

    def test_deploy_task_builds_first_and_copies_zip(self):
        deploy_task = next(task for task in self.tasks["tasks"] if task["label"] == "Deploy plugin over SSH")
        self.assertEqual(deploy_task["dependsOn"], "Build plugin")
        self.assertEqual(deploy_task["command"], "scp")
        self.assertIn("_site/stashAppAdvancedRating.zip", deploy_task["args"][0])
        self.assertIn("${input:remotePath}", deploy_task["args"][1])

    def test_deploy_inputs_do_not_collect_passwords(self):
        input_ids = {task_input["id"] for task_input in self.tasks["inputs"]}
        self.assertEqual(input_ids, {"remoteHost", "remoteUser", "remotePath"})


if __name__ == "__main__":
    unittest.main()
