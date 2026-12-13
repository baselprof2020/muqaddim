"""Optional realistic-avatar integration (paid third-party APIs).

muqaddim's free core renders designed animated scenes with a neural
voiceover — no account or API key needed. Realistic talking-head avatars
are provided by paid services such as HeyGen or D-ID; they require the
user's own API key and their own pricing/terms.

This module intentionally contains **no fake integration**: it only
defines the configuration shape and raises a clear error until a real
provider client is implemented. Contributions welcome — see
CONTRIBUTING.md. The script/scene pipeline in :mod:`muqaddim.script` is
provider-agnostic, so an avatar client only needs to turn each scene's
``narration`` text into a video clip.
"""

from __future__ import annotations

import os
from dataclasses import dataclass

__all__ = ["AvatarConfig", "AvatarNotConfigured", "render_avatar_video"]

#: Providers with a documented public API that a client could target.
KNOWN_PROVIDERS = ("heygen", "d-id")


class AvatarNotConfigured(RuntimeError):
    """Raised when avatar rendering is requested but not available."""


@dataclass(frozen=True)
class AvatarConfig:
    """Configuration for a paid avatar provider (user's own API key)."""

    provider: str = "heygen"
    api_key: str = None
    avatar_id: str = None

    @classmethod
    def from_env(cls, provider: str = "heygen") -> "AvatarConfig":
        """Read ``MUQADDIM_AVATAR_API_KEY`` / ``MUQADDIM_AVATAR_ID``."""
        return cls(
            provider=provider,
            api_key=os.environ.get("MUQADDIM_AVATAR_API_KEY"),
            avatar_id=os.environ.get("MUQADDIM_AVATAR_ID"),
        )


def render_avatar_video(scenes, output, config: AvatarConfig = None):
    """Render ``scenes`` with a realistic avatar — not yet implemented.

    Raises:
        AvatarNotConfigured: always, with guidance. Use the free core
            (:func:`muqaddim.make_video`) meanwhile, or implement a
            provider client and contribute it back.
    """
    config = config or AvatarConfig.from_env()
    if config.provider not in KNOWN_PROVIDERS:
        raise AvatarNotConfigured(
            f"unknown avatar provider {config.provider!r}; "
            f"known providers: {list(KNOWN_PROVIDERS)}")
    if not config.api_key:
        raise AvatarNotConfigured(
            f"{config.provider} avatars need your own paid API key "
            "(set MUQADDIM_AVATAR_API_KEY). muqaddim's free core needs "
            "no key: use make_video() / the muqaddim CLI instead.")
    raise AvatarNotConfigured(
        f"a {config.provider} client is not implemented in muqaddim yet; "
        "the free designed-scene pipeline is fully functional meanwhile. "
        "Contributions of a provider client are welcome.")
