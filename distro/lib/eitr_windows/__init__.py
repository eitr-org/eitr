"""Windows on Eitr: dockur/windows container lifecycle, wizard and FreeRDP 3 launch."""
from .config import (
    CONTAINER_NAME,
    DEFAULT_DISK_GB,
    DEFAULT_IDLE_MINUTES,
    EDITIONS,
    IMAGE,
    RDP_HOST,
    RDP_PORT,
    WEB_PORT,
)
from .regional import KEYBOARDS, LANGUAGES

__all__ = [
    "CONTAINER_NAME",
    "DEFAULT_DISK_GB",
    "DEFAULT_IDLE_MINUTES",
    "EDITIONS",
    "IMAGE",
    "KEYBOARDS",
    "LANGUAGES",
    "RDP_HOST",
    "RDP_PORT",
    "WEB_PORT",
]
