[app]
title = JyotiSangam
package.name = jyotisangam
package.domain = org.jyotisangam
source.dir = .
source.include_exts = py,kv,png,jpg,svg,json,txt
version = 0.1.0
icon.filename = assets/jyotisangam_logo.png
requirements = python3,kivy
orientation = portrait
fullscreen = 0
android.permissions = INTERNET
android.api = 36
android.build_tools_version = 36.0.0
android.minapi = 31
android.ndk = 28c
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True
android.allow_backup = True
p4a.bootstrap = sdl2
[buildozer]
log_level = 2
warn_on_root = 1
