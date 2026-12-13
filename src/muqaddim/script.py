"""Marketing-script generation for muqaddim.

Turns a business offer into a short scene-by-scene script
(hook -> offer -> details -> call to action) using per-niche templates.
Arabic is the primary language; English templates are included too.
"""

from __future__ import annotations

from dataclasses import dataclass

__all__ = ["Scene", "NICHES", "LANGUAGES", "build_script", "script_from_text"]

#: Supported niches (canonical names).
NICHES = ("market", "restaurant", "trainer", "generic")

#: Friendly aliases accepted for niches.
_NICHE_ALIASES = {
    "shop": "market",
    "store": "market",
    "grocery": "market",
    "supermarket": "market",
    "food": "restaurant",
    "cafe": "restaurant",
    "coach": "trainer",
    "fitness": "trainer",
    "gym": "trainer",
    "general": "generic",
}

#: Supported script languages.
LANGUAGES = ("ar", "en")


@dataclass(frozen=True)
class Scene:
    """One scene of the video.

    Attributes:
        kind: ``hook``, ``offer``, ``details``, ``cta`` or ``custom``.
        headline: Big on-screen text for the scene.
        narration: The line spoken by the voiceover (also shown as the
            burned-in caption).
    """

    kind: str
    headline: str
    narration: str


def _canonical_niche(niche: str) -> str:
    key = (niche or "generic").strip().lower()
    key = _NICHE_ALIASES.get(key, key)
    if key not in NICHES:
        raise ValueError(
            f"unknown niche {niche!r}; choose from {list(NICHES)} "
            f"(aliases: {sorted(_NICHE_ALIASES)})"
        )
    return key


# Template placeholders: {offer} {business} {address} {phone} {details}
# Each template is a list of (kind, headline, narration) tuples.
_TEMPLATES = {
    "ar": {
        "market": [
            ("hook", "خبر حلو لأهالينا!",
             "يا جماعة، الخبر اللي مستنيينه وصل عند {business}!"),
            ("offer", "{offer}",
             "{offer}، وبجودة تليق بيكم وبأسعار على قد الإيد."),
            ("details", "طازة ومتوفر دلوقتي",
             "{details}"),
            ("cta", "{business}",
             "مستنيينكم في {business}{address_part}، "
             "تعالوا شوفوا بنفسكم، ومتفوتوش العرض!"),
        ],
        "restaurant": [
            ("hook", "جوعان؟ اسمع دي!",
             "لو جوعان وبتدور على أكلة تفتح النفس، "
             "يبقى لازم تسمع الخبر ده من {business}!"),
            ("offer", "{offer}",
             "{offer}، طعم هيخليك ترجع تاني وتالت."),
            ("details", "طعم يستاهل التجربة",
             "{details}"),
            ("cta", "{business}",
             "اطلب دلوقتي من {business}{address_part}، "
             "وخلي وجبتك الجاية علينا!"),
        ],
        "trainer": [
            ("hook", "جاهز تبدأ التغيير؟",
             "لو عايز تغيّر جسمك وحياتك، "
             "يبقى العرض ده من {business} معمول عشانك!"),
            ("offer", "{offer}",
             "{offer}، بخطة مدروسة ومتابعة خطوة بخطوة."),
            ("details", "ابدأ من النهاردة",
             "{details}"),
            ("cta", "{business}",
             "احجز مكانك دلوقتي مع {business}{address_part}، "
             "وابدأ رحلتك من النهاردة!"),
        ],
        "generic": [
            ("hook", "عرض يستاهل انتباهك!",
             "عندنا خبر حلو من {business}، اسمعه للآخر!"),
            ("offer", "{offer}",
             "{offer}، بجودة عالية وسعر مناسب."),
            ("details", "ليه تختارنا؟",
             "{details}"),
            ("cta", "{business}",
             "تواصل مع {business}{address_part} النهاردة، "
             "ومتفوتش الفرصة!"),
        ],
    },
    "en": {
        "market": [
            ("hook", "Great news, neighbours!",
             "Hey everyone, the news you have been waiting for "
             "just arrived at {business}!"),
            ("offer", "{offer}",
             "{offer}, with quality you can trust at a fair price."),
            ("details", "Fresh and in stock now",
             "{details}"),
            ("cta", "{business}",
             "Visit {business}{address_part} today "
             "and see it for yourself. Do not miss out!"),
        ],
        "restaurant": [
            ("hook", "Hungry? Listen to this!",
             "If you are hungry and looking for a meal worth "
             "remembering, {business} has news for you!"),
            ("offer", "{offer}",
             "{offer}, a taste that will keep you coming back."),
            ("details", "Worth every bite",
             "{details}"),
            ("cta", "{business}",
             "Order now from {business}{address_part} "
             "and make your next meal one to remember!"),
        ],
        "trainer": [
            ("hook", "Ready to change?",
             "If you want to change your body and your life, "
             "this offer from {business} was made for you!"),
            ("offer", "{offer}",
             "{offer}, with a proven plan and step-by-step coaching."),
            ("details", "Start today",
             "{details}"),
            ("cta", "{business}",
             "Book your spot with {business}{address_part} today "
             "and start your journey now!"),
        ],
        "generic": [
            ("hook", "An offer worth your attention!",
             "We have great news from {business}. "
             "Listen until the end!"),
            ("offer", "{offer}",
             "{offer}, with high quality at a fair price."),
            ("details", "Why choose us?",
             "{details}"),
            ("cta", "{business}",
             "Contact {business}{address_part} today "
             "and do not miss this chance!"),
        ],
    },
}

_DEFAULT_DETAILS = {
    "ar": {
        "market": "كل اللي محتاجه بيتك هتلاقيه عندنا، "
                  "طازة كل يوم وخدمة بابتسامة.",
        "restaurant": "مكونات طازة، تحضير على أصوله، "
                      "وخدمة سريعة ترضيك كل مرة.",
        "trainer": "برامج مناسبة لكل المستويات، "
                   "ومتابعة مستمرة لحد ما توصل لهدفك.",
        "generic": "جودة نثق فيها، وأسعار تناسب الكل، "
                   "وخدمة عملاء تهتم بيك فعلًا.",
    },
    "en": {
        "market": "Everything your home needs, fresh every day, "
                  "served with a smile.",
        "restaurant": "Fresh ingredients, made with care, "
                      "and fast friendly service every time.",
        "trainer": "Programs for every level, with continuous "
                   "follow-up until you reach your goal.",
        "generic": "Quality we stand behind, fair prices, "
                   "and customer care that truly looks after you.",
    },
}


def build_script(
    offer: str,
    business: str,
    *,
    niche: str = "generic",
    language: str = "ar",
    address: str = None,
    phone: str = None,
    details: str = None,
) -> list:
    """Build a 4-scene marketing script from niche templates.

    Args:
        offer: The offer being advertised (e.g. "صدور سمك فيليه بلدي وصلت").
        business: Business name shown and spoken in the video.
        niche: One of ``market``, ``restaurant``, ``trainer``, ``generic``
            (aliases like ``shop``/``coach`` are accepted).
        language: ``ar`` (default) or ``en``.
        address: Optional address, spoken/shown in the final scene.
        phone: Optional phone number, appended to the final scene.
        details: Optional custom "details" line; a niche default is used
            when omitted.

    Returns:
        A list of :class:`Scene` (hook, offer, details, cta).
    """
    if not offer or not offer.strip():
        raise ValueError("offer must not be empty")
    if not business or not business.strip():
        raise ValueError("business must not be empty")
    if language not in LANGUAGES:
        raise ValueError(
            f"unknown language {language!r}; choose from {list(LANGUAGES)}"
        )
    niche = _canonical_niche(niche)

    if address:
        address_part = f" في {address}" if language == "ar" else f" at {address}"
    else:
        address_part = ""

    values = {
        "offer": offer.strip().rstrip(".!؟?"),
        "business": business.strip(),
        "address": (address or "").strip(),
        "address_part": address_part,
        "phone": (phone or "").strip(),
        "details": (details or _DEFAULT_DETAILS[language][niche]).strip(),
    }

    scenes = []
    for kind, headline, narration in _TEMPLATES[language][niche]:
        scenes.append(
            Scene(
                kind=kind,
                headline=headline.format(**values),
                narration=narration.format(**values),
            )
        )

    if phone:
        last = scenes[-1]
        call = f" أو كلمنا على {phone.strip()}" if language == "ar" \
            else f" Or call us on {phone.strip()}."
        scenes[-1] = Scene(last.kind, last.headline, last.narration + call)
    return scenes


def script_from_text(text: str) -> list:
    """Build scenes from a custom script.

    Lines (or ``|``-separated parts) become scenes. A part may use
    ``headline :: narration`` to set the on-screen headline separately;
    otherwise the headline is the narration itself.
    """
    if not text or not text.strip():
        raise ValueError("script text must not be empty")
    parts = []
    for chunk in text.replace("|", "\n").splitlines():
        chunk = chunk.strip()
        if chunk:
            parts.append(chunk)
    if not parts:
        raise ValueError("script text must not be empty")

    scenes = []
    for part in parts:
        if "::" in part:
            headline, narration = (p.strip() for p in part.split("::", 1))
        else:
            headline = narration = part
        if not narration:
            raise ValueError(f"scene has no narration text: {part!r}")
        scenes.append(Scene(kind="custom", headline=headline or narration,
                            narration=narration))
    return scenes
