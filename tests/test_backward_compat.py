import pytest
import warnings
from pathlib import Path
from rimage import Image


# Path to test fixtures
FIXTURES_DIR = Path(__file__).parent / "fixtures"
TEST_PHOTO = FIXTURES_DIR / "test_photo.jpg"


class TestBackwardCompatibility:
    """Test deprecated methods for backward compatibility"""

    def test_calculate_md5_deprecated_warning(self):
        """Test that calculate_md5() emits deprecation warning"""
        with open(TEST_PHOTO, 'rb') as f:
            imageblob = f.read()

        img = Image(imageblob=imageblob)

        # Test that deprecation warning is raised
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            md5 = img.calculate_md5()

            assert len(w) == 1
            assert issubclass(w[0].category, DeprecationWarning)
            assert "calculate_md5() is deprecated" in str(w[0].message)
            assert "use md5() instead" in str(w[0].message)

        # Verify the result is correct
        assert md5 == "73ade368f7fd4a858decb05d065f8984"
        img.close()

    def test_calculate_phash_deprecated_warning(self):
        """Test that calculate_phash() emits deprecation warning"""
        with open(TEST_PHOTO, 'rb') as f:
            imageblob = f.read()

        img = Image(imageblob=imageblob)

        # Test that deprecation warning is raised
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            phash = img.calculate_phash()

            assert len(w) == 1
            assert issubclass(w[0].category, DeprecationWarning)
            assert "calculate_phash() is deprecated" in str(w[0].message)
            assert "use phash() instead" in str(w[0].message)

        # Verify the result is correct
        assert phash == "f4b883c6338bc3cc"
        img.close()

    def test_calculate_md5_returns_same_as_md5(self):
        """Test that calculate_md5() returns same result as md5()"""
        with open(TEST_PHOTO, 'rb') as f:
            imageblob = f.read()

        img = Image(imageblob=imageblob)

        # Suppress warnings for this test
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            old_result = img.calculate_md5()

        new_result = img.md5()

        assert old_result == new_result
        img.close()

    def test_calculate_phash_returns_same_as_phash(self):
        """Test that calculate_phash() returns same result as phash()"""
        with open(TEST_PHOTO, 'rb') as f:
            imageblob = f.read()

        img = Image(imageblob=imageblob)

        # Suppress warnings for this test
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            old_result = img.calculate_phash()

        new_result = img.phash()

        assert old_result == new_result
        img.close()

    def test_calculate_md5_from_file(self):
        """Test that calculate_md5() works when loaded from file"""
        img = Image(file=str(TEST_PHOTO))

        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            md5 = img.calculate_md5()

        assert md5 is not None
        assert isinstance(md5, str)
        assert len(md5) == 32
        img.close()

    def test_old_skyroads_style_with_warnings_suppressed(self):
        """Test that old skyroads code still works (with warnings suppressed)"""
        with open(TEST_PHOTO, 'rb') as f:
            imageblob = f.read()

        # Original skyroads usage
        img = Image(imageblob=imageblob)

        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            md5 = img.calculate_md5()
            phash = img.calculate_phash()

        img.close()

        # Verify results
        assert isinstance(md5, str)
        assert len(md5) == 32
        assert isinstance(phash, str)
        assert len(phash) == 16
