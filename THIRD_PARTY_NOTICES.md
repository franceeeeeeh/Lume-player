# Third-party components

The Player license applies to original work. Each dependency retains its own terms. See package-lock.json, src-tauri/Cargo.lock and runtime/requirements.txt for the build inputs.

| Component | Terms and notices |
| --- | --- |
| Lume Core | Apache-2.0. See runtime/licenses/LICENSE and NOTICE. |
| Inter via Fontsource | SIL OFL 1.1. Retain Inter-LICENSE with the font. Respect reserved names when modifying fonts. |
| React and React DOM | MIT. See licenses/React-MIT and licenses/ReactDOM-MIT. |
| Lucide | ISC and MIT. See licenses/Lucide. |
| Tauri | MIT or Apache-2.0. See licenses/Tauri-MIT and LICENSE. Audit individual plugins and crates separately. |
| pygame-ce | LGPL-2.1-or-later. See runtime/licenses/LGPL-2.1 and the [upstream project](https://github.com/pygame-community/pygame-ce). |
| ModernGL and glcontext | MIT. See runtime/licenses/moderngl-LICENSE and glcontext-LICENSE. |
| CPython | [PSF license and incorporated notices](https://docs.python.org/3/license.html). Include the license from the actual interpreter distribution. |
| PyInstaller | [GPL with bootloader exception](https://pyinstaller.org/en/stable/license.html). Review the exception and terms for any modifications before distributing. |

## Before distributing a compiled application

The local build script is for development. It does not assemble a complete binary compliance package. Inventory the actual bundle, including SDL and other libraries inside the frozen runner, Rust dependencies and generated JavaScript. Collect and ship their exact copyright, permission and license notices. Keep MIT notices with copies and substantial portions. Retain Apache notices and identify modified files.

For LGPL components, supply the applicable license texts and corresponding source including patches and build scripts, or another method expressly permitted by the applicable version. Permit debugging of modifications and provide a working way to replace or relink the library, including the necessary materials and instructions to rebuild and re-sign the runner. Verify replacement on the target platform. A one-file executable alone does not establish compliance. Review signing, installation information and any additional distribution obligations before releasing binaries.

Signal uses a static Medium instance of Inter Latin from @fontsource-variable/inter. The font is distributed under SIL OFL 1.1. See Inter-LICENSE, also bundled in the runner.
