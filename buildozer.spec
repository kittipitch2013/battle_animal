[app]
title = Battle Animal
package.name = battleanimal
package.domain = com.ming.game
source.dir = .
source.include_exts = py,png,jpg,wav,mp3,ogg,ttf,json
version = 1.0.0

requirements = python3,kivy==2.3.0,cython==3.0.10,pyjnius,android

orientation = landscape
fullscreen = 1

android.permissions = INTERNET,com.android.vending.BILLING
android.gradle_dependencies = com.android.billingclient:billing:6.2.1
android.api = 34
android.build_tools_version = 34.0.0
android.minapi = 21
android.release_artifact = aab
android.archs = arm64-v8a
android.accept_sdk_license = True

[buildozer]
log_level = 2
warn_on_root = 1
