# Orchard OS

An iPhone-style home screen and apps, written in Blood 0.0.26 and run in the iOS simulator.
An original project: not made or endorsed by Apple, and not a replacement for iOS. It is one app.

## Demo

[![Watch the demo](demo/poster.jpg)](demo/OrchardOS_demo.mp4)

77 seconds. Input was scripted and most loading waits are cut.

## Run

    ./build.sh          # builds and launches on the first iPhone simulator
    DEVICE=<udid> ./build.sh

## What is in it

- Lock screen, home screen with two widgets, glass dock, painted wallpaper (dark and light).
- 3D-style icons and wallpaper are original, drawn at launch by `host/Art.m`.
- App layouts: weather card, market list, media cards, avatars, article cards.
- 35 apps that call public APIs needing no key (`core/apps.blood`).
- Calculator, Notes (saved on the phone), Settings (dark / light).
- API Library: 2,859 entries from github.com/public-apis/public-apis (MIT). Search them and open
  their docs. Most are only listed: many need a key, and each would need its own screen.

## Layout

- `core/` Blood: all drawing, state and JSON parsing.
- `host/` Objective-C: Blood's iOS adapter (`host/blood_ui`, MIT, see its LICENSE), patched by
  `tools/patch_host.py` to add networking, the clock, the catalog, artwork and edge-to-edge drawing.
- `tools/catalog.py` regenerates `host/catalog.tsv` from the public-apis README.

## Check

    cd core && blood test && blood check
    python3 tools/live_check.py     # calls every live API
    tools/shot.sh "t:200,400;w:2" /tmp/home.png 15    # scripted tap and screenshot

## Limits

- Simulator only; never run on a real iPhone.
- The APIs are third parties: they can change, rate-limit or disappear.
- Searches go to those services. "My IP" sends your IP address to ipapi.co.
- Weather and others are for non-commercial use under their providers' terms; check before shipping.
- Results show initials, not cover art or photos. The glass is Blood's own effect, not Apple's
  Liquid Glass. Blood is pre-alpha.

## Demo video

    python3 tools/record_demo.py && python3 tools/make_demo.py   # writes ~/Desktop/OrchardOS_demo.mp4

Trim times in `tools/make_demo.py` match one recording; check them after re-recording.

## Credits

- `host/blood_ui/`: files from Blood's UI package, MIT (`host/blood_ui/LICENSE`).
- `host/catalog.tsv`: derived from public-apis, MIT (`host/catalog-LICENSE`).

Requires Blood 0.0.26, Xcode and an iOS simulator.

## License

MIT (`LICENSE`). Bundled third-party files keep their own notices (see Credits).
