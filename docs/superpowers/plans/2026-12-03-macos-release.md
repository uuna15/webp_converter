# macOS release implementation plan

**Goal:** Publish v1.1.0 with Apple Silicon and Intel macOS apps and Windows executable.
**Architecture:** Shared Pillow conversion, CLI on Windows, Tk desktop entry point on macOS with native OpenDocument handling. PyInstaller builds on each target platform; release only after all builds and tests succeed.
**Authorization:** User approved the recommended .app approach and explicitly requested direct implementation and release without further design questions.

## Tasks
- [ ] Add failing tests for batch conversion, transparency, invalid inputs, duplicate names, and opening the output folder once.
- [ ] Implement shared conversion and platform-specific folder opening; remove unused plyer dependency.
- [ ] Add macOS Tk file picker and native document event handler, with tests for multiple batches and failures.
- [ ] Add pinned dependencies, version, PyInstaller spec and three-platform Actions workflow with packaged executable smoke tests.
- [ ] Update README and release notes; run tests and inspect build output, obtain independent code review.
- [ ] Commit and push, monitor CI, publish v1.1.0 only with all three verified artifacts.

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
