<p align="center"><img src="dock.svg" width="80" alt="Lume Player logo"></p>

# Lume Player

A desktop library and presenter for interactive, real-time Lume presentations. Organize decks locally, choose a starting scene and present from a window or in full screen.

![Signal, from a sampled wave to a live spatial sculpture](docs/signal.gif)

## Three built-in presentations

### Signal

Follow a synthetic wave as it splits into phase-shifted traces and folds into a surface. In scenes four and five, drag to turn the shape or use A and D. Press R to return to the opening. The silent preview uses frames from the actual OpenGL layer. Software playback uses fewer traces and a wireframe treatment.

### Gridline

Size a solar installation in a live energy dashboard. Drag the slider or press A and D to vary peak output between 1 and 10 kW. The chart and daily totals update together. This illustrative 24-hour model assumes no battery and uses synthetic demand and generation.

### Drift

Choose a heading with A or D or click the chart controls. Watch the crossing unfold, then advance to see whether you reached the beacon. Choose again to explore the other outcome. The currents are fictional.

All three are silent, trusted English presentations shipped with the app. Press R to restart one. Gridline and Drift draw in software, with a texture compositor on OpenGL. Signal also uses procedural GPU geometry. Imported v1 documents cannot supply shaders or executable code.

The three entries appear after setup. Removing a demo keeps it hidden across launches. **Settings → Maintenance → Reset all settings** restores all three after setup, while clearing your other settings and library references. Your files stay on disk. Upgrades retain previous Signal removal and add the other two if the catalog has room. No example files are copied into your projects.

![Library with Signal, Gridline and Drift](docs/gallery.png)

[Setup](docs/setup.png) · [Settings](docs/settings.png) · English UI captured in Chromium with a test desktop bridge.

## Working with presentations

- **Open** adds a reference to an existing file. **Import presentation** validates a deck and copies it into the configured projects directory without overwriting a file.
- Drag one card onto another to create a group. Grouping changes the local catalog and leaves files in place.
- Use the details menu to select the first scene. During playback use arrows or Space to advance, B to blank and resume, F11 to toggle full screen and Esc to exit.
- Reset clears local preferences, references and access grants. Original documents stay on disk.

Player is separate from the [Lume Core Python engine](https://github.com/franceeeeeeh/lume_core). The React interface talks to a Rust host that launches a bundled Python runner using [lume-core 0.5.0rc1](https://pypi.org/project/lume-core/0.5.0rc1/). This repository contains no editor or hosted service.

## Build on Apple Silicon

The owner tested 0.2.1 on Apple Silicon. Version 0.2.2 is a source candidate pending native verification. This is a source distribution. Use native arm64 Terminal with Xcode Command Line Tools, Python 3.12 available as python3.12, Node.js 22.12 or later with npm, and stable Rust with Cargo. The first build needs network access for dependencies.

~~~sh
git clone https://github.com/franceeeeeeh/Lume-player.git
cd Lume-player
bash mac-setup.sh
~~~

The script installs JavaScript dependencies, creates a project-local Python environment, freezes the runner, runs document checks and builds the Tauri application. It applies an ad hoc development signature, audits linked libraries, creates a local disk image and launches a temporary copy to check startup.

| Output | Location |
| --- | --- |
| Application | src-tauri/target/release/bundle/macos/Lume Player.app |
| Local disk image | output/Lume-Player-0.2.2-arm64.dmg |
| Linkage audit and launch trace | output/otool.txt and output/launch.log |

Close the test copy before installing. Open the local disk image and drag Lume Player to Applications. Preserve any older copy you still need. This procedure provides no Developer ID signing or notarization. If macOS blocks the app, stop and review its provenance and signing status. Keep Gatekeeper enabled.

## Development and tests

~~~sh
npm ci
npm run build
python3.12 test_projects.py
bash runtime/prepare.sh
python3.12 check.py
(cd src-tauri && cargo test --locked)
~~~

The runner preparation step requires Python 3.12 and a compatible platform. Native tests require Tauri build prerequisites. On Linux see [Tauri prerequisites](https://v2.tauri.app/start/prerequisites/) and linux-test.sh. For UI tests install Playwright in an isolated Python environment, set CHROME to a Chromium executable and run python3.12 test_one.py after the frontend build. The browser test uses a simulated native bridge. The original Orbit fixture in runtime is for development checks only.

## FAQ

**Can I run any Python presentation?** Player accepts a restricted declarative JSON format, Lume v1, up to 64 KiB. It supports text and parametric rings. Documents cannot supply Python code or external asset paths. See runtime/deck.py for validation.

**Where are files stored?** Imported copies use Documents/Lume/Projects by default, with a home-directory fallback or a user-selected location. The catalog and settings are local and unencrypted. There is no account or cloud synchronization.

**Does it work offline?** The built app includes the runtime. Playback does not require a development toolchain. The update channel is unconfigured by default.

**What about Windows and Linux?** Native distribution packages are unverified on both. Directory operations currently rely on Unix APIs. Linux software OpenGL testing does not establish physical GPU compatibility.

## License

[Apache-2.0](LICENSE) for original Player code and artwork. See [NOTICE](NOTICE), [third-party terms](THIRD_PARTY_NOTICES.md) and the [changelog](CHANGELOG.md).

## Languages and sizing in 0.2.2

Choose Italiano or English before entering the optional name during setup. Settings → General changes the language immediately. Player uses the system language exposed by the webview on first launch and after factory reset. Italian locales select Italian, all others select English. No language setting is sent to a remote service. The two flags are decorative. The language names are accessible to screen readers. Document content, local names, tags, file paths and raw technical output retain their original values.

The shared translator is in i18n.ts with Italian source labels and en.json. Stored preference identifiers remain stable. Custom Tauri menu commands and the presenter hints follow the selected language. Predefined system commands, file dialogs, OS errors and permission prompts may follow the OS. This build has not been compiled on macOS here.

The initial logical size is also the minimum for each stage. Setup uses 720 × 664 and the library uses 1120 × 760, limited to 90% of available width and 86% of available height. Tauri uses logical units. Check dragging, maximize, full screen, small displays, moving between displays and Retina scaling on the target Mac. The minimum is computed on entry to each stage.

## Startup timing

After the build, from the project directory run the following. The test opens the bundled internal fixture in a short windowed test and exits automatically.

~~~sh
python3.12 measure_start.py "src-tauri/target/release/bundle/macos/Lume Player.app/Contents/Resources/engine/runner"
~~~

Run once cold and twice warm. Each sample launches inspect and test sequentially. Process-to-Python includes one-file extraction and interpreter startup. Inspect total includes document validation. Python-to-frame includes imports, validation, scene creation and rendering up to the first Core frame callback. The callback does not measure the moment pixels reach the display. The script excludes the Tauri IPC and webview, presenter full-screen transition and human input. The production path still inspects metadata and validates the file again during playback. The status is shown during the blocking runner request, including while the player window is in front.

## Verification

Use npm ci and npm run build, then run python3.12 test_languages.py and python3.12 test_one.py with Playwright and CHROME configured. The tests use local Chromium, temporary profiles and simulated native responses for desktop-only controls. Screenshots in screens are browser captures. No DMG accompanies this candidate.

Run runtime/.env/bin/python test_signal.py for controller checks. With Playwright installed, python3.12 test_signal_ui.py connects Chromium to the Python runner in CPU test mode through a test adapter. Set RUNNER_PYTHON to override the interpreter. capture.py streams 1280×720 RGB24 frames at 24 fps via EGL, bottom row first. Native macOS playback and packaging for this revision still need verification.

Run `runtime/.env/bin/python test_studies.py` to exercise all 18 scenes and the live controls. Add `--egl` on systems with an EGL context to verify the GL layers. The Mac script checks the cover files before building and plays each bundled example headlessly on CPU from a temporary installation of the newly mounted image. Check native interaction and graphics on your target Mac before distribution.
