[app]
title = JyotiSangam
package.name = jyotisangam
package.domain = org.jyotisangam
source.dir = .
source.include_exts = py,kv,png,jpg,svg,json,txt
version = 0.1.0
icon.filename = assets/jyotisangam_logo.png
requirements = python3==3.12.10,hostpython3==3.12.10,kivy==2.3.1,requests>=2.32.4,<3,certifi
orientation = portrait
fullscreen = 0
android.permissions = INTERNET
android.api = 36
android.minapi = 31
android.ndk = 28c
android.sdk_path = /usr/local/lib/android/sdk
android.ndk_path = /usr/local/lib/android/sdk/ndk/28.2.13676358
android.skip_update = True
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True
android.allow_backup = False
p4a.bootstrap = sdl2
p4a.branch = develop
p4a.commit = 9205f9f4ba8596f55dd2842750b42f3b5729ca2f
[buildozer]
log_level = 2
warn_on_root = 1
