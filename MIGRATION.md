# Migration Guide

This guide helps you migrate from the individual image utility implementations to the unified `rimage` library.

## Installation

1. Install the rimage library:

```bash
cd /Users/runarbuvik/git/runarb/rimage
pip install .
```

For perceptual hash support (needed for skyroads project):

```bash
pip install .[hash]
```

## Migration Steps

### 1. bolig.ai Project

**Original import:**
```python
from bolig.utils.image import Image
```

**New import:**
```python
from rimage import Image
```

**Code changes:** None required! The API is 100% backwards compatible.

**Example:**
```python
# This code works unchanged
img = Image(imageblob)
width, height = img.size
thumb_bytes, w, h = img.thumbnail()
img.close()
```

---

### 2. skyroads Project

**Original import:**
```python
from cc.utils.image import Image, get_location, get_datetime
```

**New import:**
```python
from rimage import Image, get_location, get_datetime
```

**Code changes:** None required! All features are preserved.

**Example:**
```python
# This code works unchanged
img = Image(imageblob=blob)
location = img.location
md5 = img.calculate_md5()
phash = img.calculate_phash()
img.close()
```

**Note:** Make sure to install with `pip install .[hash]` to get imagehash support.

---

### 3. road_conditions Project

**Original import:**
```python
from cc.utils.image import Image, get_location
```

**New import:**
```python
from rimage import Image, get_location
```

**Code changes:** None required! All features are preserved.

**Example:**
```python
# This code works unchanged
img = Image(file=filepath)
location = img.location
thumb_bytes, w, h = img.thumbnail(width=800, height=600)
img.save('output.jpg')
bytes_data = img.asbytes()
img.close()
```

---

## Testing Your Migration

After updating imports, run your existing tests to ensure everything works:

```bash
# In each project
pytest tests/
```

## Rollback Plan

If you need to rollback, simply revert the import changes. The old `image.py` files can remain in place during the transition period.

## Benefits of Migration

1. **Single source of truth**: One library to maintain instead of three
2. **All features available**: Every project gets access to all features (MD5, phash, GPS, etc.)
3. **Bug fixes propagate**: Fix once, benefit everywhere
4. **Consistent behavior**: Same logic across all projects
5. **Better tested**: Unified test suite covers all use cases

## Support

If you encounter any issues during migration, check:
1. Verify `rimage` is installed: `pip list | grep rimage`
2. For phash support: `pip list | grep imagehash`
3. Run the rimage tests: `cd /Users/runarbuvik/git/runarb/rimage && pytest`
