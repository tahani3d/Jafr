[app]

title = Jafr
package.name = jafr
package.domain = org.tahani
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,txt
version = 1.0.0
requirements = python3,kivy==2.3.0,arabic-reshaper,python-bidi
orientation = portrait
fullscreen = 0

android.permissions =

# Android build settings
android.api = 35
android.minapi = 24
android.ndk = 27c
android.accept_sdk_license = True
android.archs = arm64-v8a, armeabi-v7a
android.enable_androidx = True

[buildozer]
log_level = 2
warn_on_root = 1
