# مقدّم (muqaddim) — فيديوهات تسويقية للمشروعات الصغيرة من غير كاميرا

[![PyPI version](https://img.shields.io/pypi/v/muqaddim.svg)](https://pypi.org/project/muqaddim/)
[![PyPI downloads](https://img.shields.io/pypi/dm/muqaddim.svg)](https://pypi.org/project/muqaddim/)
[![tests](https://github.com/baselprof2020/muqaddim/actions/workflows/tests.yml/badge.svg)](https://github.com/baselprof2020/muqaddim/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

[English](README.md)

كتير من أصحاب المشروعات الصغيرة عايزين ينشروا فيديوهات تسويقية، بس مش
عايزين يظهروا قدام الكاميرا، ومش قادرين على تكلفة فريق تصوير. **مقدّم**
بيحوّل العرض المكتوب لفيديو عمودي جاهز للنشر: بيكتب سيناريو تسويقي قصير
من قوالب حسب المجال، وبيضيف تعليق صوتي بالعربي، ومشاهد مصممة متحركة،
ونصوص مصاحبة مدمجة في الفيديو. مجاني ومفتوح المصدر ومن غير مفاتيح API.

![ملصق تجريبي — عرض فيليه البحيرى ماركت](samples/demo-poster.png)

▶️ فيديو تجريبي: [`samples/demo-elbeheiry-market.mp4`](samples/demo-elbeheiry-market.mp4)
(37 ثانية، 1080×1920) — اتعمل بنفس الأمر اللي تحت لماركت حقيقي في إسنا.

## البداية السريعة

```bash
pip install muqaddim
```

```bash
muqaddim "صدور سمك فيليه بلدي وصلت" \
  --business "البحيرى ماركت" \
  --niche market \
  --address "بداية شارع السعودية، إسنا" \
  -o video.mp4
```

النتيجة فيديو عمودي 1080×1920 (حوالي 30 ثانية) من أربع مشاهد: تشويق ←
العرض ← التفاصيل ← دعوة للزيارة، جاهز لفيسبوك ريلز وتيك توك وواتساب.

كمكتبة بايثون:

```python
from muqaddim import make_video

make_video(
    "صدور سمك فيليه بلدي وصلت",
    "البحيرى ماركت",
    "video.mp4",
    niche="market",
    address="بداية شارع السعودية، إسنا",
)
```

## المميزات

- **قوالب سيناريو حسب المجال** — متجر `market`، مطعم `restaurant`، مدرب
  `trainer`، عام `generic`؛ بالعربي أولًا والإنجليزية متاحة
  (`--language en`). أو هات سيناريوك بنفسك (`--script` / `--script-file`،
  كل مشهد في سطر، وبصيغة `العنوان :: الكلام` لو حبيت).
- **تعليق صوتي عربي مجاني** — أصوات مصرية عصبية
  (`ar-EG-SalmaNeural` و`ar-EG-ShakirNeural`) عبر edge-tts من غير مفتاح
  API. ولو الخدمة مش متاحة على شبكتك، بيتحول تلقائيًا لـ gTTS وبيقولك —
  عمره ما بيطلع فيديو صامت من غير ما تعرف (`--no-voice` اختيار صريح).
- **مشاهد مصممة متحركة** — تشكيل عربي واتجاه RTL صح، خط Cairo مدمج،
  أربع ثيمات (`midnight` و`teal` و`sunset` و`sand`)، اسم المشروع في
  الأعلى، عناوين كبيرة، نصوص مصاحبة مدمجة، زوم بطيء وتلاشي ناعم.
- **من غير إعداد ffmpeg** — بيستخدم ffmpeg النظام لو موجود، وإلا النسخة
  المدمجة مع `imageio-ffmpeg`.

## حدود صريحة

- **النسخة المجانية مشاهد مصممة متحركة + تعليق صوتي**، مش شخص واقعي
  بيتكلم. الشخصيات الافتراضية الواقعية (HeyGen وD-ID) خدمات مدفوعة
  محتاجة مفتاح API بتاعك؛ المشروع فيه هيكل إعداد موثّق (`muqaddim.avatar`)
  للتكامل ده، ومكتوب بوضوح إنه لسه مش منفّذ بدل ما يتزيّف.
- التعليق الصوتي محتاج إنترنت. من غير إنترنت استخدم `--no-voice`.
- القوالب نقطة بداية؛ لصوت مميز اكتب سيناريوك بـ `--script`.

## التطوير

```bash
pip install -e .
pip install pytest
python -m pytest -q
```

بايثون ≥ 3.9، رخصة MIT، وخط Cairo المدمج برخصة SIL OFL 1.1.

مشروعات شقيقة لنفس المؤلف:
[egyptian-national-id](https://github.com/baselprof2020/egyptian-national-id)
و[bitaqa](https://github.com/baselprof2020/bitaqa).
