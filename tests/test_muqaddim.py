"""Tests for muqaddim: scripts, scene rendering, CLI, avatar stub, e2e."""

import os

import pytest

from muqaddim import (
    AvatarConfig,
    AvatarNotConfigured,
    build_script,
    make_video,
    render_avatar_video,
    render_scene,
    script_from_text,
)
from muqaddim.cli import build_parser
from muqaddim.video import find_ffmpeg


# --- script generation ---------------------------------------------------

@pytest.mark.parametrize("niche", ["market", "restaurant", "trainer", "generic"])
@pytest.mark.parametrize("language", ["ar", "en"])
def test_build_script_all_niches_and_languages(niche, language):
    scenes = build_script("خصم كبير النهاردة", "محل النور",
                          niche=niche, language=language)
    assert [s.kind for s in scenes] == ["hook", "offer", "details", "cta"]
    assert all(s.headline and s.narration for s in scenes)
    assert "خصم كبير النهاردة" in scenes[1].narration
    assert "محل النور" in scenes[0].narration
    assert "محل النور" in scenes[3].narration


def test_build_script_address_and_phone_in_cta():
    scenes = build_script("عرض اليوم", "البحيرى ماركت", niche="market",
                          address="بداية شارع السعودية، إسنا",
                          phone="01000000000")
    assert "بداية شارع السعودية، إسنا" in scenes[3].narration
    assert "01000000000" in scenes[3].narration


def test_build_script_custom_details():
    scenes = build_script("عرض", "محل", details="تفاصيل خاصة بينا")
    assert scenes[2].narration == "تفاصيل خاصة بينا"


def test_niche_aliases():
    assert build_script("عرض", "محل", niche="shop")[0].kind == "hook"
    assert build_script("عرض", "محل", niche="coach")[0].kind == "hook"


def test_build_script_rejects_bad_input():
    with pytest.raises(ValueError):
        build_script("", "محل")
    with pytest.raises(ValueError):
        build_script("عرض", "")
    with pytest.raises(ValueError):
        build_script("عرض", "محل", niche="spaceship")
    with pytest.raises(ValueError):
        build_script("عرض", "محل", language="fr")


def test_script_from_text_lines_and_headlines():
    scenes = script_from_text("عنوان أول :: كلام المشهد الأول\nالمشهد الثاني")
    assert len(scenes) == 2
    assert scenes[0].headline == "عنوان أول"
    assert scenes[0].narration == "كلام المشهد الأول"
    assert scenes[1].headline == scenes[1].narration == "المشهد الثاني"


def test_script_from_text_pipe_separator():
    assert len(script_from_text("واحد | اتنين | تلاتة")) == 3
    with pytest.raises(ValueError):
        script_from_text("   ")


# --- scene rendering -----------------------------------------------------

def test_render_scene_size_and_mode():
    scene = build_script("صدور سمك فيليه بلدي وصلت", "البحيرى ماركت",
                         niche="market")[1]
    img = render_scene(scene, "البحيرى ماركت", theme="teal",
                       index=1, total=4)
    assert img.size == (1080, 1920)
    assert img.mode == "RGB"


@pytest.mark.parametrize("theme", ["midnight", "teal", "sunset", "sand"])
def test_render_scene_all_themes(theme):
    scene = build_script("عرض", "محل")[0]
    img = render_scene(scene, "محل", theme=theme, size=(540, 960))
    assert img.size == (540, 960)


def test_render_scene_unknown_theme():
    scene = build_script("عرض", "محل")[0]
    with pytest.raises(ValueError):
        render_scene(scene, "محل", theme="neon")


# --- CLI -----------------------------------------------------------------

def test_cli_parsing():
    args = build_parser().parse_args([
        "صدور سمك فيليه بلدي وصلت", "--business", "البحيرى ماركت",
        "--niche", "market", "--address", "بداية شارع السعودية، إسنا",
        "-o", "video.mp4",
    ])
    assert args.offer == "صدور سمك فيليه بلدي وصلت"
    assert args.business == "البحيرى ماركت"
    assert args.niche == "market"
    assert args.output == "video.mp4"
    assert args.language == "ar"
    assert args.no_voice is False


def test_cli_business_is_required():
    with pytest.raises(SystemExit):
        build_parser().parse_args(["عرض"])


# --- avatar stub (honest, optional, paid) --------------------------------

def test_avatar_requires_own_api_key(monkeypatch):
    monkeypatch.delenv("MUQADDIM_AVATAR_API_KEY", raising=False)
    with pytest.raises(AvatarNotConfigured, match="API key"):
        render_avatar_video([], "out.mp4", AvatarConfig(provider="heygen"))


def test_avatar_unknown_provider():
    with pytest.raises(AvatarNotConfigured, match="unknown avatar provider"):
        render_avatar_video([], "out.mp4",
                            AvatarConfig(provider="nope", api_key="x"))


# --- end-to-end smoke (silent, small, needs ffmpeg) ----------------------

def _ffmpeg_available():
    try:
        find_ffmpeg()
        return True
    except Exception:
        return False


@pytest.mark.skipif(not _ffmpeg_available(), reason="ffmpeg unavailable")
def test_make_video_silent_smoke(tmp_path):
    output = tmp_path / "smoke.mp4"
    result = make_video(
        script="أهلًا بيكم :: أهلًا بيكم في محلنا\n"
               "عرض اليوم :: عرض اليوم يستاهل التجربة",
        business="محل النور", output=str(output),
        no_voice=True, size=(540, 960), fps=24,
    )
    assert result == str(output)
    assert output.exists() and output.stat().st_size > 10_000
