"""muqaddim (مقدّم) — marketing videos for small businesses, no camera needed.

Turn an offer into a ready-to-post vertical MP4 with a generated script,
Arabic voiceover, designed animated scenes and burned-in captions:

    >>> from muqaddim import make_video
    >>> make_video("صدور سمك فيليه بلدي وصلت", "البحيرى ماركت", "video.mp4",
    ...            niche="market", address="بداية شارع السعودية، إسنا")
"""

from .avatar import AvatarConfig, AvatarNotConfigured, render_avatar_video
from .scenes import DEFAULT_SIZE, THEMES, render_scene
from .script import LANGUAGES, NICHES, Scene, build_script, script_from_text
from .video import VideoError, make_video
from .voice import ENGINES, VOICES, VoiceError

__version__ = "0.1.0"

__all__ = [
    "make_video",
    "build_script",
    "script_from_text",
    "render_scene",
    "Scene",
    "NICHES",
    "LANGUAGES",
    "THEMES",
    "VOICES",
    "ENGINES",
    "DEFAULT_SIZE",
    "VoiceError",
    "VideoError",
    "AvatarConfig",
    "AvatarNotConfigured",
    "render_avatar_video",
    "__version__",
]
