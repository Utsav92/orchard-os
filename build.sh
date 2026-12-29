#!/bin/sh
# Builds Orchard OS and runs it on the booted iPhone simulator.
set -eu
cd "$(dirname "$0")"
mkdir -p build/OrchardOS.app
(cd core && blood build core --release --emit staticlib --target ios-sim-arm64 --emit-header ../build/BloodApp.h -o ../build/libcore.a)
python3 tools/check_catalog.py host/catalog.tsv
xcrun -sdk iphonesimulator clang -target arm64-apple-ios17.4-simulator -fobjc-arc -std=gnu2x -O2 \
  -Ibuild -Ihost -Ihost/blood_ui -Ihost/blood_ui/mac \
  host/main.m host/BloodViewController.m host/Art.m host/blood_ui/mac/metal_mac.m build/libcore.a \
  -framework UIKit -framework Metal -framework QuartzCore -framework CoreText -framework CoreGraphics \
  -framework ImageIO -framework UniformTypeIdentifiers -framework CoreVideo -framework IOSurface -framework Foundation \
  -o build/OrchardOS.app/OrchardOS
# The first iPhone simulator, booted if needed. Set DEVICE=<udid> to choose one.
DEVICE=${DEVICE:-$(xcrun simctl list devices available | grep -E '^ +iPhone' | grep -m1 -oE '[0-9A-F]{8}-[0-9A-F-]{27}')}
xcrun simctl boot "$DEVICE" 2>/dev/null || true
open "$(xcode-select -p)/../Applications/DeviceHub.app" 2>/dev/null || true
cp host/Info.plist host/catalog.tsv build/OrchardOS.app/
codesign --force --sign - build/OrchardOS.app
xcrun simctl install "$DEVICE" build/OrchardOS.app
xcrun simctl terminate "$DEVICE" dev.orchard.os 2>/dev/null || true
xcrun simctl launch "$DEVICE" dev.orchard.os
