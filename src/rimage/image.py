import logging
import io
import hashlib
import warnings
from datetime import datetime
from decimal import Decimal
from typing import Any, Dict, Optional
from PIL import Image as PILImage, ExifTags, ImageOps
from PIL.ExifTags import GPSTAGS
import imagehash

log = logging.getLogger(__name__)

# From https://gitlab.com/-/snippets/2215069
def get_gps_info(exif_data: Dict[str, Any]) -> Dict[str, Any]:
    """Get GPS Info data as a human readable dict."""
    gps_info = exif_data.get("GPSInfo", {})
    return {GPSTAGS.get(key, key): value for key, value in gps_info.items()}


def _get_gps_coord(coord_name: str, gps_info: Dict[str, Any]) -> Optional[float]:
    """Get and convert GPS Info coordinates."""
    coord_key = f"GPS{coord_name.capitalize()}"
    coord_value = gps_info.get(coord_key)
    if coord_value is None:
        return None

    d, m, s = coord_value
    decimal_degrees = (
        Decimal(d.numerator) / Decimal(d.denominator)
        + Decimal(m.numerator) / Decimal(m.denominator) / Decimal(60)
        + Decimal(s.numerator) / Decimal(s.denominator) / Decimal(3600)
    )

    coord_ref_key = f"{coord_key}Ref"
    coord_ref = gps_info.get(coord_ref_key)
    if coord_ref in {"S", "W"}:
        decimal_degrees *= -1

    return round(float(decimal_degrees), ndigits=7)


def _get_altitude(exif_geo: Dict[str, Any]) -> Optional[float]:
    altitude = exif_geo.get("GPSAltitude")
    if altitude is None:
        return None

    altitude_ref = exif_geo.get("GPSAltitudeRef")
    if altitude_ref == 1:
        altitude *= -1

    return altitude


def get_location(exif_data: Dict[str, Any]) -> Dict[str, Optional[float]]:
    """
    Returns the latitude, longitude and altitude, if available
    """
    gps_info = get_gps_info(exif_data)

    location = {
        "lat": _get_gps_coord("Latitude", gps_info),
        "lng": _get_gps_coord("Longitude", gps_info),
        "altitude": _get_altitude(gps_info),
    }
    return {k: v for k, v in location.items() if v is not None}


def get_datetime(exif_data: Dict[str, Any]) -> Optional[datetime]:
    return exif_data.get("DateTimeOriginal")


class Image:

    def __init__(self, imageblob=None, file=None, formats=None):
        """
        formats: the Pillow format names the image may be in, e.g.
        ["JPEG", "PNG", "WEBP"]. Anything else raises
        PIL.UnidentifiedImageError without its decoder being tried. None
        accepts every format Pillow can open.
        """

        if imageblob:
            self.imageblob = imageblob
            self.inimage = io.BytesIO(imageblob)
            self.im = PILImage.open(self.inimage, formats=formats)
        elif file:
            # Read bytes from file-like object for MD5 calculation
            if hasattr(file, 'read'):
                # Save current position if seekable
                if hasattr(file, 'seek') and hasattr(file, 'tell'):
                    pos = file.tell()
                    file.seek(0)
                    self.imageblob = file.read()
                    file.seek(pos)
                else:
                    # Not seekable, read once
                    self.imageblob = file.read()

                # Create new BytesIO from stored bytes for PIL
                self.inimage = io.BytesIO(self.imageblob)
                self.im = PILImage.open(self.inimage, formats=formats)
            else:
                # If it's a path string, open and read it
                with open(file, 'rb') as f:
                    self.imageblob = f.read()
                self.inimage = io.BytesIO(self.imageblob)
                self.im = PILImage.open(self.inimage, formats=formats)
        else:
            raise ValueError("Set imageblob or file")

        # Only some formats (JPEG, PNG, WebP, ...) carry EXIF and have _getexif
        getexif = getattr(self.im, "_getexif", None)
        exif = getexif() if getexif else None
        if exif:
            self.exif = dict((ExifTags.TAGS[k], v) for k, v in exif.items() if k in ExifTags.TAGS)
        else:
            self.exif = None

    @property
    def size(self):
        return self.im.size

    @property
    def format(self):
        """The Pillow name of the format the image was read as, e.g. "JPEG"."""
        return self.im.format

    @property
    def mimetype(self):
        """The MIME type of the format the image was read as, e.g. "image/jpeg"."""
        # A JPEG with several frames (many phone cameras) is read as MPO, and
        # is still a JPEG file to everything that serves or displays it
        if self.im.format == "MPO":
            return "image/jpeg"
        return PILImage.MIME.get(self.im.format)

    @property
    def location(self):

        if not self.exif or "GPSInfo" not in self.exif:
            log.info("Note: File have no GPSInfo tag")
            return None

        return get_location(self.exif)

    @property
    def orientation(self):
        # Finds orientation

        if self.exif and 'Orientation' in self.exif:
            return self.exif['Orientation']
        return None

    def thumbnail(self, width=1000, height=600):

        # If an image has an EXIF Orientation tag, return a new image that is transposed accordingly. Otherwise, return a copy of the image.
        tm = ImageOps.exif_transpose(self.im)

        tm.thumbnail((width, height))

        outimage = io.BytesIO()
        tm.convert('RGB').save(outimage, "JPEG", optimize=True, progressive=True)
        width, height = tm.size

        _thumbnail = outimage.getvalue()

        tm.close()

        return _thumbnail, width, height

    def close(self):
        if hasattr(self, 'im') and self.im:
            self.im.close()
        if hasattr(self, 'inimage') and self.inimage:
            self.inimage.close()

    def verify(self):
        return self.im.verify()

    def getdata(self):
        return self.im.getdata()

    def md5(self) -> str:
        """
        Calculate MD5 hash for the image.

        Works with images loaded from both imageblob and file parameters.
        The file content is read and stored during initialization.

        Returns:
            MD5 hash as hex string
        """
        return hashlib.md5(self.imageblob).hexdigest()

    def phash(self) -> str:
        """
        Calculate perceptual hash (phash) for the image using the existing PIL Image.

        Returns:
            Perceptual hash as hex string
        """
        return str(imagehash.phash(self.im))

    def calculate_md5(self) -> str:
        """
        Calculate MD5 hash for the image.

        .. deprecated:: 0.2.0
            Use :meth:`md5` instead. This method will be removed in version 2.0.0.

        Returns:
            MD5 hash as hex string
        """
        warnings.warn(
            "calculate_md5() is deprecated, use md5() instead",
            DeprecationWarning,
            stacklevel=2
        )
        return self.md5()

    def calculate_phash(self) -> str:
        """
        Calculate perceptual hash (phash) for the image using the existing PIL Image.

        .. deprecated:: 0.2.0
            Use :meth:`phash` instead. This method will be removed in version 2.0.0.

        Returns:
            Perceptual hash as hex string
        """
        warnings.warn(
            "calculate_phash() is deprecated, use phash() instead",
            DeprecationWarning,
            stacklevel=2
        )
        return self.phash()

    def convert(self, mode=None):
        return self.im.convert(mode)

    def save(self, filename):
        return self.im.save(filename)

    def asbytes(self):
        outimage = io.BytesIO()
        self.im.save(outimage, format='JPEG')

        ret = outimage.getvalue()

        outimage.close()

        return ret
