"""rimage - Unified image processing library"""

from .image import (
    Image,
    get_gps_info,
    get_location,
    get_datetime,
)

__version__ = "0.1.0"
__all__ = ["Image", "get_gps_info", "get_location", "get_datetime"]
