#!/usr/bin/env python3
"""Apply the guarded Python 3.12 Android startup-path fix to pinned p4a."""
from pathlib import Path
import sys

if len(sys.argv) != 2:
    raise SystemExit("usage: patch_p4a_startup.py PATH_TO_START_C")

path = Path(sys.argv[1])
source = path.read_text(encoding="utf-8")
old = """            wchar_t wchar_zip_path[256];
            wchar_t wchar_modules_path[256];
            swprintf(wchar_zip_path, 256, L"%s/stdlib.zip", python_bundle_dir);
            swprintf(wchar_modules_path, 256, L"%s/modules", python_bundle_dir);

            config.module_search_paths_set = 1;
            PyWideStringList_Append(&config.module_search_paths, wchar_zip_path);
            PyWideStringList_Append(&config.module_search_paths, wchar_modules_path);"""
new = """            char zip_path[512];
            char modules_path[512];
            int zip_len = snprintf(zip_path, sizeof(zip_path),
                                   "%s/stdlib.zip", python_bundle_dir);
            int modules_len = snprintf(modules_path, sizeof(modules_path),
                                       "%s/modules", python_bundle_dir);
            if (zip_len < 0 || (size_t)zip_len >= sizeof(zip_path) ||
                modules_len < 0 || (size_t)modules_len >= sizeof(modules_path) ||
                !file_exists(zip_path) || !dir_exists(modules_path)) {
                LOGP("Python bundle paths are invalid: stdlib=%s modules=%s",
                     zip_path, modules_path);
                PyConfig_Clear(&config);
                return -1;
            }

            /* Convert Android UTF-8 filesystem paths explicitly before adding
             * them to PyConfig. PyWideStringList_Append copies each string. */
            wchar_t *wchar_zip_path = Py_DecodeLocale(zip_path, NULL);
            wchar_t *wchar_modules_path = Py_DecodeLocale(modules_path, NULL);
            if (wchar_zip_path == NULL || wchar_modules_path == NULL) {
                LOGP("Could not decode Python bundle paths to wide strings");
                PyMem_RawFree(wchar_zip_path);
                PyMem_RawFree(wchar_modules_path);
                PyConfig_Clear(&config);
                return -1;
            }

            config.module_search_paths_set = 1;
            PyStatus path_status = PyWideStringList_Append(
                &config.module_search_paths, wchar_zip_path);
            if (!PyStatus_Exception(path_status)) {
                path_status = PyWideStringList_Append(
                    &config.module_search_paths, wchar_modules_path);
            }
            PyMem_RawFree(wchar_zip_path);
            PyMem_RawFree(wchar_modules_path);
            if (PyStatus_Exception(path_status)) {
                LOGP("Could not configure Python module search paths: %s",
                     path_status.err_msg ? path_status.err_msg : "unknown error");
                PyConfig_Clear(&config);
                return -1;
            }
            LOGP("Python stdlib path: %s", zip_path);
            LOGP("Python native modules path: %s", modules_path);"""
if old not in source:
    if "Python stdlib path:" in source:
        raise SystemExit("startup path patch already present; refusing to patch twice")
    raise SystemExit("expected upstream Python 3.12 path block was not found")
source = source.replace(old, new, 1)
source = source.replace(
    '      /* PythonActivity exports PYTHONHOME/PYTHONPATH for legacy startup.
       * Do not let those values override the explicit embedded stdlib paths. */
      LOGP("Ignoring inherited Python path environment: PYTHONHOME=%s PYTHONPATH=%s",
           getenv("PYTHONHOME") ? getenv("PYTHONHOME") : "(unset)",
           getenv("PYTHONPATH") ? getenv("PYTHONPATH") : "(unset)");
      config.use_environment = 0;
      config.user_site_directory = 0;
      /* PythonActivity exports PYTHONHOME/PYTHONPATH for legacy startup.
       * Do not let those values override the explicit embedded stdlib paths. */
      LOGP("Ignoring inherited Python path environment: PYTHONHOME=%s PYTHONPATH=%s",
           getenv("PYTHONHOME") ? getenv("PYTHONHOME") : "(unset)",
           getenv("PYTHONPATH") ? getenv("PYTHONPATH") : "(unset)");
      config.use_environment = 0;
      config.user_site_directory = 0;
      PyStatus program_status = PyConfig_SetString(
          &config, &config.program_name, L"android_python");
      if (PyStatus_Exception(program_status)) {
          LOGP("Could not set Python program name: %s",
               program_status.err_msg ? program_status.err_msg : "unknown error");
          PyConfig_Clear(&config);
          return -1;
      }',
    '''      PyStatus program_status = PyConfig_SetString(
          &config, &config.program_name, L"android_python");
      if (PyStatus_Exception(program_status)) {
          LOGP("Could not set Python program name: %s",
               program_status.err_msg ? program_status.err_msg : "unknown error");
          PyConfig_Clear(&config);
          return -1;
      }''',
    1,
)
old_init = """    PyStatus status = Py_InitializeFromConfig(&config);
    if (PyStatus_Exception(status)) {
        LOGP("Python initialization failed:");
        LOGP(status.err_msg);
    }"""
new_init = """    PyStatus status = Py_InitializeFromConfig(&config);
    if (PyStatus_Exception(status)) {
        LOGP("Python initialization failed:");
        LOGP(status.err_msg ? status.err_msg : "unknown Python initialization error");
        PyConfig_Clear(&config);
        return -1;
    }
    PyConfig_Clear(&config);"""
if old_init not in source:
    raise SystemExit("expected Py_InitializeFromConfig block was not found")
source = source.replace(old_init, new_init, 1)
path.write_text(source, encoding="utf-8")
print(f"Patched {path}")
