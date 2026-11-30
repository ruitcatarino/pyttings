# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

Types of changes:
- **Added** for new features.
- **Changed** for changes in existing functionality.
- **Deprecated** for soon-to-be removed features.
- **Removed** for now removed features.
- **Fixed** for any bug fixes.
- **Security** in case of vulnerabilities.


## [Unreleased](https://github.com/ruitcatarino/pyttings/compare/3.1.0...HEAD)

## [3.1.0](https://github.com/ruitcatarino/pyttings/compare/3.0.0...3.1.0) - 30-11-2026
### Added
- Add `Calculated` for `Annotated` settings calculated from other settings with an arbitrary function; calculated settings work with any return type, are cached like other settings, cannot be set through environment variables, follow environment overrides of their inputs, and raise `SettingMisconfigured` on circular dependencies
- Add `Validated` for `Annotated` settings checked by a function receiving the setting value; a `False` result raises `SettingMisconfigured` on eager load or first lazy access, it can be combined with `Calculated`, and `override_settings`/`Settings.override` validate overridden values before applying them

### Fixed
- Eager loading now fills the settings cache in place, so calculated settings that read other calculated settings, and validators on settings read by calculated settings, run only once as documented
- `typed_settings()` now considers annotation-only declarations from both module attributes and annotations, accepting valid annotation-only and calculated settings while rejecting unknown annotation-only settings instead of failing later on attribute access
- Environment values that convert to `None` are no longer mistaken for missing settings, so `Literal[None, ...]`, annotation-only `None` settings, and unions such as `int | None` accept `"None"`; `None` annotations now only accept `"None"` instead of any string

## [3.0.0](https://github.com/ruitcatarino/pyttings/compare/2.3.0...3.0.0) - 27-11-2026
### Added
- Add support for `Literal` type hints, including `str` and `int` literals, mixed literals, and literals nested in unions and collections
- Ship a `py.typed` marker so downstream type checkers use pyttings' type annotations
- Add `override_settings`, a test helper that works as a context manager and as a function or class decorator, with nested overrides and async support

### Changed
- Annotation-only settings with no default are now required: eager loading raises `SettingMisconfigured` at startup when their environment variable is missing, and lazy loading raises it on first access
- Drop Python 3.10 support; the minimum supported version is now Python 3.11
- `make test` now runs the test suite on Python 3.11-3.14; `make test-current` runs only the current environment and is used by the CI matrix

### Fixed
- Annotation-only settings (for example `ONLY_ANNOTATED: int` with no default) are now converted from environment variables instead of being returned as raw strings
- Nested and parameterized containers (e.g. `list[list[int]]`, `dict[str, list[int]]`) are now validated recursively instead of raising `TypeError`; `Any`, `None`, and unions containing `Literal` inside containers are also supported
- Custom class conversion methods now resolve postponed (`from __future__ import annotations`) and explicitly quoted parameter annotations before converting values

## [2.3.0](https://github.com/ruitcatarino/pyttings/compare/2.2.0...2.3.0) - 24-11-2026
### Changed
- Fixed-length tuples are validated per position: `tuple[int, str]` accepts `(1, "b")`, and `tuple[int]` accepts exactly one element (previously any number of ints)
### Fixed
- `tuple[int, str, ...]` and other misplaced `...` are now rejected instead of being validated loosely or crashing
- Invalid `Decimal` values raise `SettingMisconfigured` instead of leaking `decimal.InvalidOperation`
- `Optional[int]` (and other unions with `None`) rejects invalid values instead of accepting any string

## [2.2.0](https://github.com/ruitcatarino/pyttings/compare/2.1.0...2.2.0) - 17-11-2026
### Added
- Add option to eager load (opposite of lazy load) the settings
- Add coverage to the Makefile `test` step
- Add `typed_settings()` helper to expose `settings` with the settings module's static types, enabling IDE "go to definition"
### Fixed
- Fixed eager loading ignoring environment variable overrides (values were cached under the prefixed name, e.g. `PYTTING_DEBUG` instead of `DEBUG`)

## [2.1.0](https://github.com/ruitcatarino/pyttings/compare/2.0.0...2.1.0) - 27-02-2025
### Fixed
- Fixed detection and support for `typing.Union`, ensuring compatibility alongside `|`

## [2.0.0](https://github.com/ruitcatarino/pyttings/compare/1.1.0...2.0.0) - 23-02-2025
### Added
- Type Hint Support: Automatically converts environment variables to their expected types
- Union Type Support: Allows settings to accept multiple possible types
- Collection Type Validation: Ensures list, tuple, set, and dict elements match expected types
- Custom Class Parsers: Supports `__pyttings_convert__` or a user-defined method for parsing settings into custom objects

## [1.1.0](https://github.com/ruitcatarino/pyttings/compare/1.0.0...1.1.0) - 01-02-2025
### Added
- Improved documentation and examples

## [1.0.0](https://github.com/ruitcatarino/pyttings/compare/0.1.0...1.0.0) - 01-02-2025
### Added
- Improved documentation
- Improved the `Makefile`

### Changed
- Changed required python version to 3.10

## [0.1.0](https://github.com/ruitcatarino/pyttings/compare/e94e2b9198c21eb73d13cd9dc63409824883ad50...0.1.0) - 01-02-2025
### Added
- Added class `Settings` and logic associated with it
- Create `Makefile` to make development and testing easier
