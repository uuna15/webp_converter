# macOS release implementation plan

**Goal:** Publish v1.1.0 with Apple Silicon and Intel macOS apps and Windows executable.
**Architecture:** Shared Pillow conversion, CLI on Windows, Tk desktop entry point on macOS with native OpenDocument handling. PyInstaller builds on each target platform; release only after all builds and tests succeed.
**Authorization:** User approved the recommended .app approach and explicitly requested direct implementation and release without further design questions.

## Tasks
- [x] Add failing tests for batch conversion, transparency, invalid inputs, duplicate names, and opening the output folder once.
- [x] Implement shared conversion and platform-specific folder opening; remove unused plyer dependency.
- [x] Add macOS Tk file picker and native document event handler, with tests for multiple batches and failures.
- [x] Add pinned dependencies, version, PyInstaller spec and three-platform Actions workflow with packaged executable smoke tests.
- [x] Update README and release notes; run tests and inspect build output, obtain independent code review.
- [x] Commit and push; CI passed on all three platforms. Tag publication is gated by the same checks.

## Review focus
- Finder drops must work on initial launch and while app is running.
- Unicode/space paths and duplicate source basenames must not lose files.
- Corrupt images and unwritable output must produce actionable feedback.
- A failed folder opener must not erase successful conversion results.
- Builds must include Tcl/Tk and WebP codecs and match the download architecture.

## Decisions
- Work in the existing clean checkout because the user requested direct development.
- No Developer ID identity was supplied: distribute ad-hoc signed macOS apps and document Gatekeeper's Open Anyway flow, without disabling system protections.
- macOS 15+ is the supported release target; use macos-15 and macos-15-intel runners.

## Verification and review record
- Independent review identified shutdown during active writes and missing packaged Finder-event coverage. Added deferred shutdown regression coverage and Launch Services cold/warm smoke tests.
- PNG color-key transparency was treated as an important correctness issue because the release promises transparent image preservation; a failing regression test now passes.
- Windows CI exposed legacy console encoding and a POSIX-path assumption in a test. UTF-8 output and an explicit PurePosixPath fixture resolve these failures.
- Local suite: 10 passed, 1 GUI test skipped (runs on graphical macOS CI).
- CI run 47062378513: Windows x64, macOS arm64, macOS x86_64 all passed unit tests, packaging and bundled conversion smoke tests. Both macOS jobs also passed Tk event tests, strict code-signature verification and actual cold/warm Launch Services document delivery.
- Local arm64 packaging and bundled conversion smoke test passed; official downloads use Python 3.12 from CI.
- No review findings remain deferred. Developer ID signing/notarization remains outside this release because no signing identity was supplied; users may need Gatekeeper's Open Anyway flow.
