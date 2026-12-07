# rimage

A unified Python library for image processing with EXIF, GPS, and thumbnail support. This library merges functionality from multiple image utility implementations into a single, drop-in replacement.

## Features

- **Multiple input methods**: Load images from bytes (imageblob) or file paths
- **EXIF data extraction**: Access orientation, GPS location, and datetime information
- **GPS location parsing**: Extract latitude, longitude, and altitude from EXIF data
- **Thumbnail generation**: Create optimized JPEG thumbnails with configurable dimensions
- **Image hashing**: Calculate MD5 and perceptual hashes (phash) for duplicate detection
- **Image operations**: Convert, save, and export images in various formats

## Installation

```bash
pip install .
```

For development:

```bash
pip install .[dev]
```

## Usage

### Basic Usage

```python
from rimage import Image

# Load from bytes
with open('image.jpg', 'rb') as f:
    img = Image(imageblob=f.read())

# Or load from file path
img = Image(file='image.jpg')

# Get image properties
print(img.size)  # (width, height)
print(img.orientation)  # EXIF orientation value
print(img.location)  # {'lat': 59.1234567, 'lng': 10.1234567, 'altitude': 123.0}

# Generate thumbnail
thumbnail_bytes, width, height = img.thumbnail(width=800, height=600)

# Calculate hashes
md5_hash = img.md5()  # Works with both imageblob and file
phash = img.phash()

# Other operations
img.verify()  # Verify image integrity
data = img.getdata()  # Get pixel data
converted = img.convert('RGB')  # Convert image mode
img.save('output.jpg')  # Save to file
jpeg_bytes = img.asbytes()  # Get as JPEG bytes

# Always close when done
img.close()
```

### GPS Location Extraction

```python
from rimage import get_location, get_gps_info, get_datetime

# These functions work with EXIF data dictionaries
img = Image(file='photo.jpg')
if img.exif:
    location = get_location(img.exif)
    gps_info = get_gps_info(img.exif)
    taken_at = get_datetime(img.exif)
```

## API Reference

### Image Class

#### `__init__(imageblob=None, file=None, formats=None)`
Create an Image instance from bytes or file path. One of `imageblob` or `file` must be provided.

`formats` limits which formats are accepted, by Pillow format name: `Image(blob, formats=["JPEG", "PNG", "WEBP"])` raises `PIL.UnidentifiedImageError` for anything else, without trying its decoder. Use it for images from untrusted sources. The default accepts every format Pillow can open.

#### Properties
- `size`: Returns `(width, height)` tuple
- `format`: Returns the Pillow format name the image was read as (e.g. `"JPEG"`)
- `mimetype`: Returns the MIME type of that format (e.g. `"image/jpeg"`)
- `location`: Returns dictionary with `lat`, `lng`, and optionally `altitude`
- `orientation`: Returns EXIF orientation value (1-8) or None

#### Methods
- `thumbnail(width=1000, height=600)`: Generate thumbnail, returns `(bytes, width, height)`
- `close()`: Close image and release resources
- `verify()`: Verify image integrity
- `getdata()`: Get pixel data
- `md5()`: Calculate MD5 hash (works with both imageblob and file)
- `phash()`: Calculate perceptual hash
- `convert(mode)`: Convert image to different mode (e.g., 'RGB')
- `save(filename)`: Save image to file
- `asbytes()`: Export image as JPEG bytes

**Deprecated methods (use new names instead):**
- `calculate_md5()` → Use `md5()` (deprecated in 0.2.0, will be removed in 2.0.0)
- `calculate_phash()` → Use `phash()` (deprecated in 0.2.0, will be removed in 2.0.0)

### Helper Functions

- `get_gps_info(exif_data)`: Extract GPS info from EXIF data
- `get_location(exif_data)`: Extract location coordinates from EXIF data
- `get_datetime(exif_data)`: Extract datetime from EXIF data

## Migration Guide

### From bolig.ai version

The original `bolig` version only accepted `imageblob`. The new version is fully compatible:

```python
# Old code works as-is
img = Image(imageblob)
```

### From skyroads version

The `skyroads` version is fully compatible. All features are preserved:

```python
# All features supported
img = Image(imageblob=blob)  # or Image(file=path)
md5 = img.md5()
phash = img.phash()
```

### From road_conditions version

The `road_conditions` version is fully compatible:

```python
# All features supported
img = Image(file=path)
img.save('output.jpg')
bytes_data = img.asbytes()
```

## License

MIT
