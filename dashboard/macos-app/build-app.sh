#!/bin/zsh
set -eu
BUILD_DIR="${0:A:h}"
DASHBOARD_DIR="${BUILD_DIR:h}"
APP_PATH="${DASHBOARD_DIR}/教材进度.app"
if [[ -L "$APP_PATH" ]]; then print '应用路径是符号链接，停止构建。' >&2; exit 1; fi
if [[ -e "$APP_PATH" && ! -f "$APP_PATH/Contents/Resources/dashboard-build-marker.txt" ]]; then
  print "已有同名应用，且不是此项目创建的应用：$APP_PATH" >&2; exit 1
fi
mkdir -p "$APP_PATH/Contents/MacOS" "$APP_PATH/Contents/Resources"
print -r -- 'vinh-material-dashboard-app-v1' > "$APP_PATH/Contents/Resources/dashboard-build-marker.txt"
print -r -- "$DASHBOARD_DIR" > "$APP_PATH/Contents/Resources/dashboard-root.txt"
cp "$BUILD_DIR/assets/AppIcon.icns" "$APP_PATH/Contents/Resources/AppIcon.icns"
cat > "$APP_PATH/Contents/Info.plist" <<'PLIST'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
<key>CFBundleDevelopmentRegion</key><string>zh_CN</string>
<key>CFBundleDisplayName</key><string>教材进度</string>
<key>CFBundleExecutable</key><string>MaterialProgress</string>
<key>CFBundleIdentifier</key><string>local.vinh.material-progress</string>
<key>CFBundleInfoDictionaryVersion</key><string>6.0</string>
<key>CFBundleName</key><string>教材进度</string>
<key>CFBundlePackageType</key><string>APPL</string>
<key>CFBundleShortVersionString</key><string>1.0</string>
<key>CFBundleVersion</key><string>1</string>
<key>CFBundleIconFile</key><string>AppIcon</string>
<key>LSMinimumSystemVersion</key><string>11.3</string>
<key>NSHighResolutionCapable</key><true/>
<key>NSPrincipalClass</key><string>NSApplication</string>
<key>NSAppTransportSecurity</key><dict><key>NSAllowsLocalNetworking</key><true/></dict>
</dict></plist>
PLIST
/usr/bin/swiftc "$BUILD_DIR/Main.swift" -o "$APP_PATH/Contents/MacOS/MaterialProgress" -framework Cocoa -framework WebKit
/usr/bin/codesign --force --sign - "$APP_PATH"
/usr/bin/codesign --verify --strict "$APP_PATH"
print "已创建：$APP_PATH"
