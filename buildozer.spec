[app]
title = Battle Animal
package.name = battleanimal
package.domain = com.ming.game
source.dir = .
source.include_exts = py,png,jpg,wav,mp3,ogg,ttf,json
version = 1.0.0

# ล็อกเวอร์ชัน Cython เป็นตระกูล 0.29 เพื่อแก้ปัญหาคอมไพล์โค้ดกราฟิก Kivy ค้าง
requirements = python3,kivy==2.3.0,cython==0.29.37,pyjnius,android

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

# บังคับตัดชุดคำสั่งจำลอง PC (idlelib) ที่ทำให้การรันก่อนหน้านี้เกิดค้างช่วงท้ายออกไป
android.exclude_packages = tkinter,idlelib,test,unittest

[buildozer]
log_level = 1
warn_on_root = 1
