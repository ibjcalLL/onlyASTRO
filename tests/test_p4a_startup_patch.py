import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PATCHER = ROOT / "tools" / "patch_p4a_startup.py"

UPSTREAM_START_C = r'''
      PyConfig config;
      PyConfig_InitPythonConfig(&config);
      config.program_name = L"android_python";
            wchar_t wchar_zip_path[256];
            wchar_t wchar_modules_path[256];
            swprintf(wchar_zip_path, 256, L"%s/stdlib.zip", python_bundle_dir);
            swprintf(wchar_modules_path, 256, L"%s/modules", python_bundle_dir);

            config.module_search_paths_set = 1;
            PyWideStringList_Append(&config.module_search_paths, wchar_zip_path);
            PyWideStringList_Append(&config.module_search_paths, wchar_modules_path);
    PyStatus status = Py_InitializeFromConfig(&config);
    if (PyStatus_Exception(status)) {
        LOGP("Python initialization failed:");
        LOGP(status.err_msg);
    }
'''


class P4AStartupPatchTests(unittest.TestCase):
    def test_android_runtime_and_host_python_versions_match(self):
        spec = (ROOT / "buildozer.spec").read_text(encoding="utf-8")
        requirements = next(
            line for line in spec.splitlines() if line.startswith("requirements =")
        )
        for item in (
            "python3==3.11.18",
            "hostpython3==3.11.18",
            "kivy==2.3.1",
            "plyer",
            "tzdata==2025.2",
            "astronomy-engine==2.1.19",
        ):
            self.assertIn(item, requirements)

    def test_patch_is_applied_and_environment_is_isolated(self):
        with tempfile.TemporaryDirectory() as directory:
            start_c = Path(directory) / "start.c"
            start_c.write_text(UPSTREAM_START_C, encoding="utf-8")

            result = subprocess.run(
                [sys.executable, str(PATCHER), str(start_c)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            patched = start_c.read_text(encoding="utf-8")

            self.assertIn("config.use_environment = 0;", patched)
            self.assertIn("config.user_site_directory = 0;", patched)
            self.assertIn("preconfig.utf8_mode = 1;", patched)
            self.assertIn("Py_PreInitialize(&preconfig)", patched)
            self.assertIn("PyConfig_InitIsolatedConfig(&config)", patched)
            self.assertIsNone(re.search(r"\bconfig\.utf8_mode", patched))
            self.assertIn("Py_DecodeLocale(zip_path, NULL)", patched)
            self.assertIn("config.module_search_paths_set = 1;", patched)
            self.assertIn("Python stdlib path:", patched)
            self.assertIn("return -1;", patched)
            self.assertNotIn("swprintf(wchar_zip_path", patched)

            # CPython 3.11 requires UTF-8 mode to be configured before
            # PyConfig initialization, and Py_DecodeLocale must only run
            # after Python preinitialization.
            preinit_index = patched.index("Py_PreInitialize(&preconfig)")
            config_index = patched.index("PyConfig_InitIsolatedConfig(&config)")
            decode_index = patched.index("Py_DecodeLocale(zip_path, NULL)")
            initialize_index = patched.index("Py_InitializeFromConfig(&config)")
            self.assertLess(preinit_index, config_index)
            self.assertLess(config_index, decode_index)
            self.assertLess(decode_index, initialize_index)

    def test_python_version_and_startup_guards_are_consistent(self):
        spec = (ROOT / "buildozer.spec").read_text(encoding="utf-8")
        android = (ROOT / ".github/workflows/android.yml").read_text(encoding="utf-8")
        release = (ROOT / ".github/workflows/release.yml").read_text(encoding="utf-8")
        for workflow in (spec, android, release):
            for item in ("python3==3.11.18", "hostpython3==3.11.18", "kivy==2.3.1"):
                self.assertIn(item, workflow)
        for item in ("tzdata==2025.2", "astronomy-engine==2.1.19"):
            self.assertIn(item, spec)
            self.assertIn(item, android)

        for workflow in (android, release):
            self.assertIn('grep -q "preconfig.utf8_mode = 1;" "$START_C"', workflow)
            self.assertIn('grep -q "Py_PreInitialize(&preconfig)" "$START_C"', workflow)
            # The word boundary matters: preconfig.utf8_mode is valid, while
            # config.utf8_mode is not a CPython 3.11 PyConfig member.
            self.assertIn("! grep -Eq", workflow)
            self.assertIn(r"config\.utf8_mode", workflow)

    def test_patch_refuses_to_run_twice(self):
        with tempfile.TemporaryDirectory() as directory:
            start_c = Path(directory) / "start.c"
            start_c.write_text(UPSTREAM_START_C, encoding="utf-8")
            first = subprocess.run(
                [sys.executable, str(PATCHER), str(start_c)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(first.returncode, 0, first.stderr)

            second = subprocess.run(
                [sys.executable, str(PATCHER), str(start_c)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertNotEqual(second.returncode, 0)
            self.assertIn("already present", second.stderr)


if __name__ == "__main__":
    unittest.main()
