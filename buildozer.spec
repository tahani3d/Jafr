[app]
title = Jafr
package.name = jafr
package.domain = org.tahani3d
source.dir = .
source.include_exts = py,png,jpg,kv,atlas
version = 1.0.2
requirements = python3,kivy==2.3.0,arabic-reshaper,python-bidi
orientation = portrait
fullscreen = 0
android.permissions = INTERNET
android.api = 35
android.minapi = 23
android.ndk = 25b
android.accept_sdk_license = True
android.archs = arm64-v8a

# Pin python-for-android to a stable release compatible with Kivy 2.3.0.
p4a.branch = v2024.01.21

[buildozer]
log_level = 2
warn_on_root = 1
