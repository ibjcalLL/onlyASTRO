# Android Python 3.11 startup contract

JyotiSangam's Android target interpreter and Buildozer hostpython are both pinned to **CPython 3.11.18** in `buildozer.spec`. The Android debug and signed-release workflows must keep that exact pair aligned and must build with the repository-pinned python-for-android checkout.

## Why UTF-8 mode is configured before PyConfig

In CPython 3.11, `utf8_mode` is a member of `PyPreConfig`, not `PyConfig`. Assigning `config.utf8_mode` is a C compilation error. UTF-8 mode also controls filesystem and locale encoding decisions made during interpreter initialization, so it must be enabled during preinitialization.

The required sequence in the patched python-for-android `start.c` is:

1. Initialize an isolated `PyPreConfig` with `PyPreConfig_InitIsolatedConfig()`.
2. Set `preconfig.utf8_mode = 1`.
3. Call `Py_PreInitialize(&preconfig)` and stop startup if the returned `PyStatus` indicates an error.
4. Initialize an isolated `PyConfig`, disable environment and user-site influence, and set the program name.
5. Construct and validate the Android `stdlib.zip` and `modules` paths.
6. Convert those UTF-8 paths with `Py_DecodeLocale()`, add them to `config.module_search_paths`, and release the temporary wide strings.
7. Call `Py_InitializeFromConfig()`; on failure, log the returned status, clear the config, and stop startup. Clear the config after successful initialization as well.

**Ordering matters:** CPython's API documentation states that `Py_DecodeLocale()` must not be called before Python preinitialization. The startup patch therefore performs the preinitialization before path conversion.

## Isolation and application paths

The isolated configuration prevents inherited `PYTHONHOME` and `PYTHONPATH` values from overriding the embedded runtime setup. The patched startup explicitly supplies the embedded standard-library archive and native module directory. python-for-android then appends its bundled `site-packages` and application path after interpreter initialization.

This is a targeted startup configuration, not a claim that the app is malware-proof or that all Android startup failures have been solved.

## Files that must stay consistent

- `buildozer.spec`: exact target Python, hostpython, Kivy and pinned python-for-android source.
- `tools/patch_p4a_startup.py`: deterministic, fail-closed patch against the pinned upstream `start.c`.
- `tests/test_p4a_startup_patch.py`: version, patch application, API correctness and call-order regression tests.
- `.github/workflows/android.yml`: applies the patch, verifies the selected checkout and validates startup API ordering before building the debug APK.
- `.github/workflows/release.yml`: applies and validates the same patch before a signed release build.
- `requirements.txt`: host-side pip dependencies only; Android runtime Python/Kivy pins remain in `buildozer.spec`.
- `README.md`: user-facing build/runtime description.

## Validation and device acceptance

CI must pass the Python tests, startup patch guards, native Android build, APK signature verification, manifest/permission audit and malware scan. A successful build proves that the source compiles and the CI checks pass; it does **not** prove that the APK launches correctly on every Android device.

The outstanding acceptance test is installation and repeated cold launch on the Redmi 13C 5G running Android 15, followed by online-only behavior and English, Bengali and Hindi report checks. Capture a fresh logcat from the first launch if Python initialization still fails. Do not label the app stable until those physical-device checks pass.

## Upstream API reference

- [CPython 3.11.18 — Python Initialization Configuration](https://docs.python.org/3.11/c-api/init_config.html)
- [PEP 587 — Python Initialization Configuration](https://peps.python.org/pep-0587/)
