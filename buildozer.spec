[app]
title = JyotiSangam
package.name = jyotisangam
package.domain = org.jyotisangam
source.dir = .
source.include_exts = py,kv,png,jpg,jpeg,svg,json,txt,ttf,otf,db
version = 0.2.0
icon.filename = assets/jyotisangam_logo.png
requirements = python3==3.11.18,hostpython3==3.11.18,kivy==2.3.1,Pillow==13.1.0,plyer,tzdata==2025.2,astronomy-engine==2.1.19,timezonefinder==6.0.1,h3==3.7.7,indic-transliteration==2.3.117,regex,toml,tqdm==4.67.1
orientation = portrait
fullscreen = 0
android.permissions = INTERNET, ACCESS_NETWORK_STATE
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
# Use the exact patched checkout prepared by the Android workflow.
# This prevents Buildozer from silently using its separate cached p4a clone.
p4a.source_dir = .p4a-source
p4a.url = https://github.com/T-Dynamos/python-for-android.git
p4a.branch = platform-tag
p4a.commit = 72c948f1de8d87cb4640d534c480b07e99f89c5b
[buildozer]
log_level = 2
warn_on_root = 1
