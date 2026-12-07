import pytest
import io
from PIL import Image as PILImage, UnidentifiedImageError
from rimage import Image, get_gps_info, get_location


def create_test_image(width=100, height=100, format='JPEG'):
    """Helper to create a test image as bytes"""
    img = PILImage.new('RGB', (width, height), color='red')
    buffer = io.BytesIO()
    img.save(buffer, format=format)
    return buffer.getvalue()


class TestImageConstruction:
    """Test different ways to construct Image objects"""

    def test_from_imageblob(self):
        imageblob = create_test_image()
        img = Image(imageblob=imageblob)
        assert img.size == (100, 100)
        img.close()

    def test_from_imageblob_positional(self):
        """Test backwards compatibility with bolig.ai version"""
        imageblob = create_test_image()
        img = Image(imageblob)
        assert img.size == (100, 100)
        img.close()

    def test_no_parameters_raises_error(self):
        with pytest.raises(ValueError, match="Set imageblob or file"):
            Image()

    def test_formats_accepts_listed_format(self):
        for fmt, mimetype in (('JPEG', 'image/jpeg'), ('PNG', 'image/png'), ('WEBP', 'image/webp')):
            img = Image(create_test_image(format=fmt), formats=['JPEG', 'PNG', 'WEBP'])
            assert img.format == fmt
            assert img.mimetype == mimetype
            img.close()

    def test_multi_frame_jpeg_is_a_jpeg(self):
        frame = PILImage.new('RGB', (100, 100), color='red')
        buffer = io.BytesIO()
        frame.save(buffer, format='MPO', save_all=True, append_images=[frame.copy()])
        img = Image(buffer.getvalue(), formats=['JPEG'])
        assert img.format == 'MPO'
        assert img.mimetype == 'image/jpeg'
        assert img.size == (100, 100)
        img.close()

    def test_formats_rejects_other_format(self):
        for fmt in ('GIF', 'TIFF', 'BMP'):
            with pytest.raises(UnidentifiedImageError):
                Image(create_test_image(format=fmt), formats=['JPEG', 'PNG', 'WEBP'])

    def test_formats_applies_to_file(self):
        with pytest.raises(UnidentifiedImageError):
            Image(file=io.BytesIO(create_test_image(format='GIF')), formats=['JPEG'])

    def test_no_formats_accepts_any_format(self):
        img = Image(create_test_image(format='GIF'))
        assert img.format == 'GIF'
        img.close()


class TestImageProperties:
    """Test Image properties"""

    def test_size_property(self):
        imageblob = create_test_image(200, 150)
        img = Image(imageblob=imageblob)
        assert img.size == (200, 150)
        img.close()

    def test_orientation_no_exif(self):
        imageblob = create_test_image()
        img = Image(imageblob=imageblob)
        assert img.orientation is None
        img.close()

    def test_location_no_gps(self):
        imageblob = create_test_image()
        img = Image(imageblob=imageblob)
        assert img.location is None
        img.close()


class TestImageMethods:
    """Test Image methods"""

    def test_thumbnail_default_size(self):
        imageblob = create_test_image(2000, 2000)
        img = Image(imageblob=imageblob)
        thumb_bytes, width, height = img.thumbnail()
        assert isinstance(thumb_bytes, bytes)
        assert width <= 1000
        assert height <= 600
        img.close()

    def test_thumbnail_custom_size(self):
        imageblob = create_test_image(2000, 2000)
        img = Image(imageblob=imageblob)
        thumb_bytes, width, height = img.thumbnail(width=500, height=300)
        assert isinstance(thumb_bytes, bytes)
        assert width <= 500
        assert height <= 300
        img.close()

    def test_md5(self):
        imageblob = create_test_image()
        img = Image(imageblob=imageblob)
        md5 = img.md5()
        assert isinstance(md5, str)
        assert len(md5) == 32  # MD5 hash is 32 hex characters
        img.close()

    def test_md5_from_file(self, tmp_path):
        # Create a temporary image file
        test_file = tmp_path / "test.jpg"
        imageblob = create_test_image()
        test_file.write_bytes(imageblob)

        img = Image(file=str(test_file))
        md5 = img.md5()
        assert md5 is not None  # MD5 now available when loaded from file
        assert isinstance(md5, str)
        assert len(md5) == 32
        img.close()

    def test_asbytes(self):
        imageblob = create_test_image()
        img = Image(imageblob=imageblob)
        result = img.asbytes()
        assert isinstance(result, bytes)
        assert len(result) > 0
        img.close()

    def test_convert(self):
        imageblob = create_test_image()
        img = Image(imageblob=imageblob)
        converted = img.convert('L')  # Convert to grayscale
        assert converted.mode == 'L'
        img.close()

    def test_verify(self):
        imageblob = create_test_image()
        img = Image(imageblob=imageblob)
        # verify() returns None if successful, raises exception if not
        result = img.verify()
        assert result is None

    def test_getdata(self):
        imageblob = create_test_image(10, 10)
        img = Image(imageblob=imageblob)
        data = img.getdata()
        assert data is not None
        img.close()


class TestHelperFunctions:
    """Test helper functions"""

    def test_get_gps_info_empty(self):
        exif_data = {}
        result = get_gps_info(exif_data)
        assert result == {}

    def test_get_location_no_gps(self):
        exif_data = {}
        result = get_location(exif_data)
        assert result == {}


class TestBackwardsCompatibility:
    """Test backwards compatibility with all three original versions"""

    def test_bolig_ai_style(self):
        """Test compatibility with bolig.ai/bolig/backend/bolig/utils/image.py"""
        imageblob = create_test_image()

        # Original bolig.ai usage
        img = Image(imageblob)
        size = img.size
        orientation = img.orientation
        thumbnail_bytes, width, height = img.thumbnail()
        img.close()

        assert size == (100, 100)
        assert isinstance(thumbnail_bytes, bytes)

    def test_skyroads_style(self):
        """Test compatibility with cc/skyroads/backend/cc/utils/image.py"""
        imageblob = create_test_image()

        # Original skyroads usage
        img = Image(imageblob=imageblob)
        size = img.size
        location = img.location
        orientation = img.orientation
        thumbnail_bytes, width, height = img.thumbnail(width=800, height=600)
        img.verify()
        data = img.getdata()
        md5 = img.md5()
        img.close()

        assert size == (100, 100)
        assert location is None  # No GPS in test image
        assert isinstance(md5, str)

    def test_road_conditions_style(self, tmp_path):
        """Test compatibility with cc/road_conditions/src/cc/utils/image.py"""
        imageblob = create_test_image()

        # Original road_conditions usage
        img = Image(imageblob=imageblob)
        size = img.size
        location = img.location
        thumbnail_bytes, width, height = img.thumbnail(width=1000, height=600)
        converted = img.convert('RGB')
        jpeg_bytes = img.asbytes()

        # Save to file
        test_file = tmp_path / "output.jpg"
        img.save(str(test_file))
        img.close()

        assert size == (100, 100)
        assert test_file.exists()
        assert isinstance(jpeg_bytes, bytes)
