[app]

# (An) Title of your application
title = Battle Animal

# (An) Package name
package.name = battleanimal

# (An) Package domain (needed for android packaging)
package.domain = com.ming.game

# (An) Source code directory
source.dir = .

# (An) Source files to include (let empty to include all the files)
source.include_exts = py,png,jpg,wav,mp3,ogg,ttf,json

# (An) Application versioning
version = 1.0.0

# (An) Application requirements
# ล็อกเวอร์ชัน Cython เป็น 0.29.37 เพื่อแก้ปัญหาคอมไพล์กราฟิก Kivy ค้างบน Android
requirements = python3,kivy==2.3.0,cython==0.29.37,pyjnius==1.6.1,android

# (An) Supported orientations
orientation = landscape

# (An) Fullscreen mode
fullscreen = 1

# =============================================================================
# Android specific configuration
# =============================================================================

# (An) Permissions
android.permissions = INTERNET,com.android.vending.BILLING

# (An) Android Gradle dependencies (สำหรับระบบซื้อของในแอป Google Play Billing)
android.gradle_dependencies = com.android.billingclient:billing:6.2.1

# (An) Android API to target
android.api = 34

# (An) Android Build Tools version to use
android.build_tools_version = 34.0.0

# (An) Minimum API required
android.minapi = 21

# (An) Android NDK version to use
# บังคับใช้รุ่น 25b เพื่อป้องกัน Buildozer ข้ามไปโหลดรุ่น r28c ซึ่งยังไม่รองรับ Kivy ในปัจจุบัน
android.ndk = 25b

# (An) Android NDK API to target
android.ndk_api = 21

# (An) Public key used for sign (if allowed by target)
android.accept_sdk_license = True

# (An) The Android architectural targets to build for
android.archs = arm64-v8a

# (An) Format used to package the app for Google Play Store (AAB)
android.release_artifact = apk

# (An) List of exclusion filters to prevent packaging PC modules
# บังคับตัดชุดคำสั่งจำลอง PC (idlelib/tkinter) ที่ทำระบบค้างตอนรวมไฟล์ออกไป
android.exclude_packages = tkinter,idlelib,test,unittest

# =============================================================================
# Buildozer configurations
# =============================================================================

[buildozer]

# (int) Log level (0 = error only, 1 = info, 2 = debug (with command output))
log_level = 1

# (int) Display warning if buildozer is run as root
warn_on_root = 1
