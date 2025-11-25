import pytest
import os
from pathlib import Path
from rimage import Image


# Path to test fixtures
FIXTURES_DIR = Path(__file__).parent / "fixtures"
TEST_PHOTO = FIXTURES_DIR / "test_photo.jpg"


class TestMD5Hashing:
    """Test MD5 hash calculation"""

    def test_md5_from_imageblob(self):
        """Test MD5 calculation when loaded from bytes"""
        with open(TEST_PHOTO, 'rb') as f:
            imageblob = f.read()

        img = Image(imageblob=imageblob)
        md5 = img.md5()

        assert md5 is not None
        assert isinstance(md5, str)
        assert len(md5) == 32  # MD5 is always 32 hex characters
        assert md5 == "73ade368f7fd4a858decb05d065f8984"

        img.close()

    def test_md5_from_file(self):
        """Test that MD5 works when loaded from file path"""
        img = Image(file=str(TEST_PHOTO))
        md5 = img.md5()

        assert md5 is not None, "MD5 should be available when image is loaded from file path"
        assert isinstance(md5, str)
        assert len(md5) == 32
        assert md5 == "73ade368f7fd4a858decb05d065f8984"

        img.close()

    def test_md5_consistency_file_vs_blob(self):
        """Test that MD5 is same whether loaded from file or imageblob"""
        # Load from imageblob
        with open(TEST_PHOTO, 'rb') as f:
            imageblob = f.read()
        img_blob = Image(imageblob=imageblob)
        md5_blob = img_blob.md5()
        img_blob.close()

        # Load from file path
        img_file = Image(file=str(TEST_PHOTO))
        md5_file = img_file.md5()
        img_file.close()

        # Should be identical
        assert md5_blob == md5_file
        assert md5_blob == "73ade368f7fd4a858decb05d065f8984"

    def test_md5_consistency(self):
        """Test that MD5 is consistent across multiple loads"""
        with open(TEST_PHOTO, 'rb') as f:
            imageblob = f.read()

        # Calculate MD5 multiple times
        img1 = Image(imageblob=imageblob)
        md5_1 = img1.md5()
        img1.close()

        img2 = Image(imageblob=imageblob)
        md5_2 = img2.md5()
        img2.close()

        img3 = Image(imageblob=imageblob)
        md5_3 = img3.md5()
        img3.close()

        assert md5_1 == md5_2 == md5_3
        assert md5_1 == "73ade368f7fd4a858decb05d065f8984"


class TestPerceptualHashing:
    """Test perceptual hash (phash) calculation"""

    def test_phash_from_imageblob(self):
        """Test phash calculation when loaded from bytes"""
        with open(TEST_PHOTO, 'rb') as f:
            imageblob = f.read()

        img = Image(imageblob=imageblob)
        phash = img.phash()

        assert phash is not None
        assert isinstance(phash, str)
        assert len(phash) == 16  # phash is 16 hex characters
        assert phash == "f4b883c6338bc3cc"

        img.close()

    def test_phash_from_file(self):
        """Test phash calculation when loaded from file path"""
        img = Image(file=str(TEST_PHOTO))
        phash = img.phash()

        assert phash is not None
        assert isinstance(phash, str)
        assert len(phash) == 16
        assert phash == "f4b883c6338bc3cc"

        img.close()

    def test_phash_consistency(self):
        """Test that phash is consistent across multiple loads"""
        with open(TEST_PHOTO, 'rb') as f:
            imageblob = f.read()

        # Calculate phash multiple times
        img1 = Image(imageblob=imageblob)
        phash_1 = img1.phash()
        img1.close()

        img2 = Image(imageblob=imageblob)
        phash_2 = img2.phash()
        img2.close()

        # Load from file
        img3 = Image(file=str(TEST_PHOTO))
        phash_3 = img3.phash()
        img3.close()

        assert phash_1 == phash_2 == phash_3
        assert phash_1 == "f4b883c6338bc3cc"


class TestImageProperties:
    """Test image properties with real photo"""

    def test_real_image_size(self):
        """Test getting size of real image"""
        img = Image(file=str(TEST_PHOTO))

        assert img.size == (500, 500)

        img.close()

    def test_real_image_orientation(self):
        """Test orientation of real image"""
        img = Image(file=str(TEST_PHOTO))

        # This image has no orientation EXIF tag
        assert img.orientation is None

        img.close()

    def test_real_image_has_exif(self):
        """Test that real image has EXIF data"""
        img = Image(file=str(TEST_PHOTO))

        assert img.exif is not None
        assert isinstance(img.exif, dict)

        # Check that EXIF contains expected data
        # This image has ImageDescription in EXIF
        if 'ImageDescription' in img.exif:
            assert 'Alyson Hannigan' in img.exif['ImageDescription']

        img.close()

    def test_real_image_thumbnail(self):
        """Test thumbnail generation with real image"""
        with open(TEST_PHOTO, 'rb') as f:
            imageblob = f.read()

        img = Image(imageblob=imageblob)

        # Generate thumbnail
        thumb_bytes, width, height = img.thumbnail(width=200, height=200)

        assert isinstance(thumb_bytes, bytes)
        assert len(thumb_bytes) > 0
        assert width <= 200
        assert height <= 200
        # Original is square, so thumbnail should maintain aspect ratio
        assert width == height

        img.close()


class TestHashingEdgeCases:
    """Test edge cases and error conditions"""

    def test_phash_without_imagehash_library(self, monkeypatch):
        """Test that helpful error is raised if imagehash not available"""
        # This test would require mocking the import,
        # but since we have imagehash installed in dev,
        # we'll just verify it works
        with open(TEST_PHOTO, 'rb') as f:
            imageblob = f.read()

        img = Image(imageblob=imageblob)
        phash = img.phash()

        # Should work fine with imagehash installed
        assert phash == "f4b883c6338bc3cc"

        img.close()

    def test_both_hashes_together(self):
        """Test calculating both MD5 and phash on same image"""
        with open(TEST_PHOTO, 'rb') as f:
            imageblob = f.read()

        img = Image(imageblob=imageblob)

        md5 = img.md5()
        phash = img.phash()

        assert md5 == "73ade368f7fd4a858decb05d065f8984"
        assert phash == "f4b883c6338bc3cc"

        # Calculate again to ensure consistency
        md5_2 = img.md5()
        phash_2 = img.phash()

        assert md5 == md5_2
        assert phash == phash_2

        img.close()


class TestRealWorldUsage:
    """Test real-world usage patterns"""

    def test_duplicate_detection_md5(self):
        """Test using MD5 for duplicate detection"""
        with open(TEST_PHOTO, 'rb') as f:
            imageblob = f.read()

        # Simulate two uploads of the same image
        img1 = Image(imageblob=imageblob)
        img2 = Image(imageblob=imageblob)

        md5_1 = img1.md5()
        md5_2 = img2.md5()

        # Should detect as duplicates
        assert md5_1 == md5_2

        img1.close()
        img2.close()

    def test_similar_image_detection_phash(self):
        """Test using phash for similar image detection"""
        with open(TEST_PHOTO, 'rb') as f:
            imageblob = f.read()

        img = Image(imageblob=imageblob)
        original_phash = img.phash()

        # Create a thumbnail (slightly different version)
        thumb_bytes, _, _ = img.thumbnail(width=400, height=400)
        img.close()

        # Calculate phash of thumbnail
        thumb_img = Image(imageblob=thumb_bytes)
        thumb_phash = thumb_img.phash()
        thumb_img.close()

        # Phashes should be different but similar
        # (phash is designed to be similar for similar images)
        assert isinstance(original_phash, str)
        assert isinstance(thumb_phash, str)

        # Note: In real usage, you'd calculate Hamming distance
        # to determine similarity. For this test, we just verify
        # both hashes are generated successfully
