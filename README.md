<p align="center"><img src="dock.svg" width="80" alt="Lume Player logo"></p>

# Lume Player

A desktop library and presenter for interactive, real-time Lume presentations. Organize decks locally, choose a starting scene and present from a window or in full screen.

![Lume Player gallery with a two-project group and a single presentation](docs/gallery.png)

*The Italian interface running in Chromium with synthetic test data. The desktop app uses Tauri.*

## Working with presentations

- **Apri** adds a reference to an existing file. **Importa presentazione** validates a deck and copies it into the configured projects directory without overwriting a file.
- Drag one card onto another to create a group. Grouping changes the local catalog and leaves files in place.
- Use the details menu to select the first scene. During playback use arrows or Space to advance, B to blank and resume, F11 to toggle full screen and Esc to exit.
- Reset clears local preferences, references and access grants. Original documents stay on disk.

Player is separate from the [Lume Core Python engine](https://github.com/franceeeeeeh/lume_core). The React interface talks to a Rust host that launches a bundled Python runner using [lume-core 0.5.0rc1](https://pypi.org/project/lume-core/0.5.0rc1/). This repository contains no editor or hosted service.

## Build on Apple Silicon

The project owner tested this Player revision on Apple Silicon. This is a source distribution. Use native arm64 Terminal with Xcode Command Line Tools, Python 3.12 available as python3.12, Node.js 22.12 or later with npm, and stable Rust with Cargo. The first build needs network access for dependencies.

~~~sh
git clone https://github.com/franceeeeeeh/Lume-player.git
cd Lume-player
bash mac-setup.sh
~~~

The script installs JavaScript dependencies, creates a project-local Python environment, freezes the runner, runs document checks and builds the Tauri application. It applies an ad hoc development signature, audits linked libraries, creates a local disk image and launches a temporary copy to check startup.

| Output | Location |
| --- | --- |
| Application | src-tauri/target/release/bundle/macos/Lume Player.app |
| Local disk image | output/Lume-Player-arm64.dmg |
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
