name: Build Android App

on:
  push:
    branches: [ main, master ]
  workflow_dispatch:

jobs:
  build:
    runs-on: ubuntu-22.04

    steps:
    - name: Checkout code
      uses: actions/checkout@v4

    - name: Set up Python
      uses: actions/setup-python@v5
      with:
        python-version: '3.10'

    - name: Set up JDK 17
      uses: actions/setup-java@v4
      with:
        distribution: 'temurin'
        java-version: '17'

    - name: Setup Android SDK
      uses: android-actions/setup-android@v3

    - name: Install Android Build-Tools
      run: |
        sdkmanager "build-tools;34.0.0" "platform-tools" "platforms;android-34"
        
        # === แฮกแก้ปัญหาเครื่องมือ Aidl ย้ายที่อยู่ ===
        # สร้างโฟลเดอร์ tools ไว้ใน Android SDK และลิงก์ไฟล์ aidl จากรุ่น 34.0.0 ไปรอไว้ล่วงหน้า
        mkdir -p ${{ env.ANDROID_HOME }}/tools
        ln -sf ${{ env.ANDROID_HOME }}/build-tools/34.0.0/aidl ${{ env.ANDROID_HOME }}/tools/aidl

    - name: Install Dependencies
      run: |
        sudo apt-get update
        sudo apt-get install -y git zip unzip openjdk-17-jdk python3-pip autoconf libtool pkg-config zlib1g-dev libncurses5-dev libncursesw5-dev libtinfo5 cmake libffi-dev libssl-dev
        pip3 install --user --upgrade buildozer cython virtualenv

    - name: Decode Keystore File
      run: |
        echo "${{ secrets.ANDROID_KEYSTORE_BASE64 }}" | base64 --decode > my-release-key.keystore

    - name: Build and Sign with Buildozer
      env:
        P4A_RELEASE_KEYSTORE: my-release-key.keystore
        P4A_RELEASE_KEYSTORE_PASSWD: ${{ secrets.KEYSTORE_PASSWORD }}
        P4A_RELEASE_KEY_ALIAS: ${{ secrets.KEY_ALIAS }}
        P4A_RELEASE_KEY_PASSWD: ${{ secrets.KEY_PASSWORD }}
        # ชี้เป้าหมายหลักให้ระบบ Buildozer ทราบจุดพิกัด SDK
        ANDROID_HOME: ${{ env.ANDROID_HOME }}
        BUILDOZER_ANDROID_SDK_DIR: ${{ env.ANDROID_HOME }}
      run: |
        export PATH=$PATH:~/.local/bin
        buildozer -v android release

    - name: Upload Signed AAB Artifact
      uses: actions/upload-artifact@v4
      with:
        name: battle-animal-release
        path: bin/*.aab
