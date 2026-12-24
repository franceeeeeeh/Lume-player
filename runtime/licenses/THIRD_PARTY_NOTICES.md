# Third-party notices

The Apache-2.0 license covers original Lume Core material. The distribution
contains no third-party implementation, binary library, bundled font or artwork.
The following runtime packages are installed separately and retain their own
copyright notices and license terms.

| Package | Relationship | License in the tested release |
| --- | --- | --- |
| [pygame-ce 2.5.9](https://pypi.org/project/pygame-ce/2.5.9/) | Direct dependency, imported as pygame | GNU Lesser General Public License v2.1 |
| [ModernGL 5.13.0](https://pypi.org/project/moderngl/5.13.0/) | Direct dependency, imported as moderngl | MIT, copyright 2017–2024 Szabolcs Dombi, Einar Forselv |
| [glcontext 3.3.0](https://pypi.org/project/glcontext/3.3.0/) | Dependency of ModernGL | MIT, copyright 2021 ModernGL Contributors |

See the license and source files for the exact versions installed. The
[LGPL 2.1 text](https://www.gnu.org/licenses/old-licenses/lgpl-2.1.html)
and the [pygame-ce source](https://github.com/pygame-community/pygame-ce)
are available upstream. Lume Core uses pygame-ce through its Python interface
and allows the installed dependency to be replaced.

If redistributing a standalone application with these libraries, review the
terms of each component, including native libraries shipped by your chosen
wheels. Preserve applicable notices and license texts. For LGPL components,
address source availability and the user's ability to modify or replace the
library as required by the applicable license. This release does not bundle
those dependencies.
