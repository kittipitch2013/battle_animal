[app]
title = Battle Animal
package.name = battleanimal
package.domain = com.ming.game
source.dir = .
source.include_exts = py,png,jpg,wav,mp3,ogg,ttf,json
version = 1.0.0

# เปลี่ยนสเปกย้ายค่าย: ถอด kivy ออก และบังคับล็อกเวอร์ชัน pygame, pyjnius, android
requirements = python3,pygame==2.5.2,pyjnius==1.6.1,android

orientation = landscape
fullscreen = 1

# เปลี่ยนจาก pygame เป็น sdl2 เพื่อรองรับแกนคอมไพล์ของระบบ Python-for-Android ยุคใหม่
android.bootstrap = sdl2

android.permissions = INTERNET,com.android.vending.BILLING
android.gradle_dependencies = com.android.billingclient:billing:6.2.1
android.api = 34
android.build_tools_version = 34.0.0
android.minapi = 21
android.ndk = 25b
android.ndk_api = 21
android.accept_sdk_license = True
android.archs = arm64-v8a
android.release_artifact = apk
android.exclude_packages = tkinter,idlelib,test,unittest

[buildozer]
log_level = 1
warn_on_root = 1
