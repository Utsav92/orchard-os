#!/bin/sh
# tools/shot.sh "<script>" out.png [seconds]: relaunch, replay input, screenshot.
D=${DEVICE:-69C5DE57-6AEC-41B1-AC91-829A04A4AB57}
xcrun simctl terminate $D dev.orchard.os 2>/dev/null
SIMCTL_CHILD_ORCHARD_SCRIPT="$1" xcrun simctl launch $D dev.orchard.os >/dev/null
sleep ${3:-7}
xcrun simctl io $D screenshot "$2" >/dev/null 2>&1
sips -Z 1100 "$2" >/dev/null
