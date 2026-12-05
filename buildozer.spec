[app]
title = Генератор паролей
package.name = passwordgen
package.domain = org.test
source.dir = .
source.include_exts = py,png,jpg,kv,atlas
version = 1.0
requirements = python3,kivy
orientation = portrait
android.accept_sdk_license = True

[buildozer]
log_level = 2
warn_on_root = 1
android.accept_sdk_license = True
android.archs = arm64-v8a
android.build_tools_version = 35.0.0
android.api = 33
android.minapi = 21
android.ndk = 25b
