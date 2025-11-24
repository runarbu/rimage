#!/usr/bin/env python3
"""
Example demonstrating basic usage of the rimage library.

This example shows all the main features and how to use them.
"""

from rimage import Image, get_location
import sys


def example_from_bytes():
    """Load and process an image from bytes"""
    print("\n=== Example 1: Load from bytes ===")

    with open('test_image.jpg', 'rb') as f:
        imageblob = f.read()

    img = Image(imageblob=imageblob)

    print(f"Image size: {img.size}")
    print(f"Orientation: {img.orientation}")
    print(f"Location: {img.location}")

    # Generate thumbnail
    thumb_bytes, width, height = img.thumbnail(width=800, height=600)
    print(f"Thumbnail size: {width}x{height}, {len(thumb_bytes)} bytes")

    # Calculate hashes
    md5 = img.calculate_md5()
    print(f"MD5 hash: {md5}")

    try:
        phash = img.calculate_phash()
        print(f"Perceptual hash: {phash}")
    except ImportError:
        print("Perceptual hash not available (install with: pip install imagehash)")

    img.close()


def example_from_file():
    """Load and process an image from file path"""
    print("\n=== Example 2: Load from file ===")

    img = Image(file='test_image.jpg')

    print(f"Image size: {img.size}")
    print(f"Orientation: {img.orientation}")

    # Save as different file
    img.save('output.jpg')
    print("Saved to output.jpg")

    # Get as bytes
    jpeg_bytes = img.asbytes()
    print(f"Exported as JPEG: {len(jpeg_bytes)} bytes")

    # Convert to grayscale
    grayscale = img.convert('L')
    print(f"Converted to grayscale: {grayscale.mode}")

    img.close()


def example_gps_extraction():
    """Extract GPS coordinates from image"""
    print("\n=== Example 3: GPS extraction ===")

    img = Image(file='test_image.jpg')

    if img.exif and 'GPSInfo' in img.exif:
        location = get_location(img.exif)
        print(f"Location: {location}")

        if 'lat' in location and 'lng' in location:
            print(f"Coordinates: {location['lat']}, {location['lng']}")
            if 'altitude' in location:
                print(f"Altitude: {location['altitude']}m")
    else:
        print("No GPS data found in image")

    img.close()


def example_thumbnail_variations():
    """Generate thumbnails with different sizes"""
    print("\n=== Example 4: Thumbnail variations ===")

    img = Image(file='test_image.jpg')
    print(f"Original size: {img.size}")

    # Default size
    thumb1, w1, h1 = img.thumbnail()
    print(f"Default thumbnail: {w1}x{h1}")

    # Custom size
    thumb2, w2, h2 = img.thumbnail(width=500, height=300)
    print(f"Custom thumbnail: {w2}x{h2}")

    # Square thumbnail
    thumb3, w3, h3 = img.thumbnail(width=400, height=400)
    print(f"Square thumbnail: {w3}x{h3}")

    img.close()


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python basic_usage.py <image_file>")
        print("\nThis script will demonstrate various rimage features.")
        sys.exit(1)

    # Replace 'test_image.jpg' with the provided file
    import os
    test_file = sys.argv[1]
    if not os.path.exists(test_file):
        print(f"Error: File not found: {test_file}")
        sys.exit(1)

    # Update examples to use the provided file
    for func in [example_from_file, example_gps_extraction, example_thumbnail_variations]:
        # Simple replacement for this example
        import inspect
        source = inspect.getsource(func)
        source = source.replace('test_image.jpg', test_file)
        exec(source)

    print("\n=== All examples completed ===")
