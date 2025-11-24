# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

`rimage` is a unified Python image processing library that merges functionality from three separate implementations:
- `/Users/runarbuvik/git/bolig.ai/bolig/backend/bolig/utils/image.py`
- `/Users/runarbuvik/git/cc/skyroads/backend/cc/utils/image.py`
- `/Users/runarbuvik/git/cc/road_conditions/src/cc/utils/image.py`

The library provides a drop-in replacement for all three versions, maintaining 100% API compatibility.

## Development Commands

### Installation with Pipenv (Recommended)
```bash
# Install all dependencies (including dev dependencies)
pipenv install --dev

# Activate the virtual environment
pipenv shell

# Run commands in the virtual environment without activating
pipenv run <command>
```

### Alternative Installation with pip
```bash
# Standard installation
pip install .

# With perceptual hash support
pip install .[hash]

# Development installation with test dependencies
pip install -e .[dev,hash]
```

### Testing
```bash
# Run all tests (with pipenv)
pipenv run pytest

# Run with coverage
pipenv run pytest --cov=rimage --cov-report=html

# Run specific test file
pipenv run pytest tests/test_image.py

# Run specific test
pipenv run pytest tests/test_image.py::TestImageConstruction::test_from_imageblob

# If using pip and activated venv
pytest
```

### Code Quality
```bash
# Lint code with pylint
pipenv run pylint src/rimage/

# Lint tests
pipenv run pylint tests/

# Lint everything
pipenv run pylint src/rimage/ tests/

# Format code (if ruff is installed)
ruff format src/ tests/

# Lint code (if ruff is installed)
ruff check src/ tests/
```

## Architecture

### Core Components

**`src/rimage/image.py`**: Main implementation containing:
- `Image` class: Primary interface for image operations
- GPS helper functions: Extract and parse GPS coordinates from EXIF data
- All methods from the three source implementations merged into one

**`src/rimage/__init__.py`**: Public API exports

### Key Design Decisions

1. **Dual Input Support**: The `Image` class accepts either `imageblob` (bytes) or `file` (path), supporting all three original implementations

2. **Required Dependencies**: `imagehash` is now a required dependency (as of 0.2.0) for consistent hash calculation

3. **EXIF Handling**: EXIF data is parsed once in `__init__` and stored in `self.exif` for efficient property access

4. **Resource Management**: The `close()` method handles both `self.im` and `self.inimage` to properly clean up resources in all initialization scenarios

5. **MD5 Calculation**: Only available when loaded from `imageblob` (not file path), since it requires the original bytes

6. **Method Naming**: Simplified hash method names in v0.2.0:
   - Preferred: `md5()`, `phash()`
   - Deprecated: `calculate_md5()`, `calculate_phash()` (backward compatible, will be removed in 2.0.0)

### Backwards Compatibility

The library maintains strict backwards compatibility:
- **bolig.ai**: Simple constructor `Image(imageblob)` works unchanged
- **skyroads**: All features preserved including MD5, phash, and configurable thumbnail sizes
- **road_conditions**: File loading, save, convert, and asbytes methods preserved

## Common Tasks

**IMPORTANT:** All large changes must be validated with pylint before committing:
```bash
pipenv run pylint src/rimage/
```
The source code should maintain a 10.00/10 score.

### Adding New Image Operations

1. Add method to `Image` class in `src/rimage/image.py`
2. Add tests in `tests/test_image.py`
3. Update README.md API reference
4. Export in `__init__.py` if it's a standalone function
5. Run pylint to validate code quality: `pipenv run pylint src/rimage/`
6. Increment version number in `pyproject.toml` and `src/rimage/__init__.py` (minor version for new features)

### Adding New GPS Functions

1. Add function to `src/rimage/image.py` (near other GPS functions)
2. Add to `__all__` in `src/rimage/__init__.py`
3. Update README.md
4. Add tests to verify GPS data extraction
5. Run pylint to validate code quality: `pipenv run pylint src/rimage/`
6. Increment version number in `pyproject.toml` and `src/rimage/__init__.py` (minor version for new features)

### Handling EXIF Data

- Access via `self.exif` dictionary (already parsed in `__init__`)
- Always check if `self.exif` exists before accessing
- Use `ExifTags.TAGS` for tag name mapping
- For GPS data, use `GPSTAGS` mapping

## Testing Strategy

Tests are organized by functionality:
- `TestImageConstruction`: Different ways to create Image objects
- `TestImageProperties`: Property accessors (size, orientation, location)
- `TestImageMethods`: All methods (thumbnail, hashing, conversion, etc.)
- `TestHelperFunctions`: Standalone GPS functions
- `TestBackwardsCompatibility`: Verify each original implementation's usage pattern

## Code Quality Standards

The project uses pylint for code quality checks. Configuration is in `.pylintrc`:
- Maximum line length: 120 characters
- Follows PEP 8 naming conventions
- Source code pylint score: 10.00/10

Key pylint settings:
- Protected access allowed for PIL internals (`_getexif`)
- Good variable names include common abbreviations: `i`, `j`, `k`, `d`, `m`, `s`, `db`, `f`, `w`, `h`, `tm`, `im`
- Docstrings are not required (implementation-focused, not library API)

**IMPORTANT:** Always run pylint before committing code changes:
```bash
# Check source code (must maintain 10.00/10)
pipenv run pylint src/rimage/

# Check tests (may have lower score due to test-specific patterns)
pipenv run pylint tests/
```

All large changes to source code must be validated with pylint and maintain the 10.00/10 score.

## Version Management

**IMPORTANT:** Before making any git commit, you must increase the version number.

Version numbers are defined in two locations and both must be updated:
1. `pyproject.toml` - line 7: `version = "X.Y.Z"`
2. `src/rimage/__init__.py` - line 10: `__version__ = "X.Y.Z"`

Versioning follows semantic versioning (semver):
- **Major (X.0.0)**: Breaking changes that affect API compatibility
- **Minor (0.X.0)**: New features, backwards-compatible additions, deprecations
- **Patch (0.0.X)**: Bug fixes, minor improvements, documentation updates

Examples:
- Adding a new method to `Image` class: increment minor version (0.1.0 → 0.2.0)
- Fixing a bug in existing functionality: increment patch version (0.1.0 → 0.1.1)
- Deprecating a method (with backward compatibility): increment minor version (0.1.0 → 0.2.0)
- Removing deprecated features: increment major version (1.9.0 → 2.0.0)
- Documentation or test changes only: increment patch version (0.1.0 → 0.1.1)

**Pre-commit checklist:**
1. Run all tests: `pipenv run pytest`
2. Run pylint: `pipenv run pylint src/rimage/`
3. Update version in both `pyproject.toml` and `src/rimage/__init__.py`
4. Commit changes

**Commit message guidelines:**
- Do NOT mention pylint scores in commit messages
- Focus on what changed and why
- Keep messages concise and descriptive

## Dependencies

**Required:**
- `Pillow>=9.0.0`: Core image processing
- `imagehash>=4.0.0`: Perceptual hash calculation for duplicate/similar image detection

**Development:**
- `pytest>=7.0.0`: Testing framework
- `pytest-cov>=4.0.0`: Coverage reporting
- `pylint>=3.0.0`: Code quality checker
