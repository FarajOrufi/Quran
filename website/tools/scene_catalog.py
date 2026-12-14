"""Presentation settings only. Scripture and event claims live in source datasets."""

# A scene can be symbolic when literal depiction would represent a prophet or the unseen.
# Durations are seconds of action; the carousel adds a separate 550ms fade.
GROUPS = {
    ('book', 5): 'adam-names musa-harun-furqan yahya-childhood muhammad-quran dawud-zabur-rule isa-spirit-teaching muhammad-jinn ilyas-call',
    ('light', 5): 'idris-raised ishaq-announced zakariya-yahya-birth ayyub-family musa-hand musa-slain-revived musa-lightning-revived isa-healing isa-dead isa-birth isa-raised muhammad-major-vision',
    ('ship', 7): 'nuh-ark',
    ('wind', 6): 'hud-rescue sulayman-wind musa-plague-lifted musa-harun-prayer yunus-people muhammad-support',
    ('camel', 6): 'salih-camel',
    ('fire', 6): 'ibrahim-fire',
    ('birds', 8): 'ibrahim-birds',
    ('stones', 5): 'lut-rescue salih-punishment lut-eyes lut-overturn shuayb-rescue musa-qarun',
    ('building', 6): 'ismail-foundations',
    ('shirt', 5): 'yusuf-shirt-sight yaqub-scent',
    ('grain', 5): 'yusuf-interpretation musa-years musa-fruits',
    ('scales', 5): 'shuayb-measures',
    ('spring', 6): 'ayyub-relief musa-water',
    ('staff', 9): 'musa-staff',
    ('sea', 8): 'musa-sea',
    ('metal', 7): 'dawud-iron',
    ('mountain', 6): 'dawud-glorification musa-mountain-raised musa-speech-mountain',
    ('hoopoe', 7): 'sulayman-hoopoe',
    ('ant', 5): 'sulayman-ant',
    ('architecture', 6): 'sulayman-jinn',
    ('throne', 6): 'sulayman-throne',
    ('plant', 6): 'yunus-gourd',
    ('fish', 7): 'yunus-rescue musa-fish-journey',
    ('nights', 5): 'zakariya-sign',
    ('cradle', 5): 'isa-cradle musa-infant-return',
    ('clay-bird', 8): 'isa-clay-bird',
    ('table', 5): 'isa-food isa-table',
    ('stars', 5): 'nuh-revealed-future muhammad-romans muhammad-dream muhammad-defeat muhammad-secret muhammad-badr',
    ('ram', 5): 'ibrahim-ransom',
    ('rain', 6): 'musa-flood',
    ('locusts', 5): 'musa-locusts musa-qummal',
    ('frogs', 5): 'musa-frogs',
    ('red-water', 5): 'musa-blood',
    ('cloud', 6): 'musa-cloud-food',
    ('copper', 6): 'sulayman-copper',
    ('wood', 5): 'sulayman-death',
    ('night-journey', 7): 'muhammad-isra',
    ('moon', 7): 'muhammad-moon',
    ('scales', 6): 'sulayman-judgment',
}
SCENES = {event_id: dict(scene=scene, durationSeconds=duration)
          for (scene, duration), ids in GROUPS.items() for event_id in ids.split()}

# A visual has its own limits, in addition to the event's scholarly qualifications.
VISUAL_NOTES = {
    'light': 'رمز ضوئي مجرد؛ لا يصوّر النبي أو جسده أو كيفية الأمر الغيبي.',
    'stars': 'رمز مجرد للوحي أو التأييد؛ لا يصوّر الملائكة أو الجن أو الغيب.',
    'stones': 'رمز حجري مجرد للقصة؛ لا يمثل أجسادًا أو كيفية العذاب.',
    'night-journey': 'معلمان رمزيان للمسجدين في ليل؛ ليست هيئة تاريخية موثقة ولا تصويرًا للنبي.',
    'locusts': 'حشرات رمزية؛ لا يختار المشهد تفسيرًا قطعيًا للقُمَّل المختلف في تفسيره.',
    'cradle': 'مهد خالٍ يرمز إلى القصة؛ لا يتضمن تصويرًا للنبي.',
    'table': 'مائدة رمزية؛ لا يحدد النص نوع الطعام أو هيئة المائدة، ويحفظ الدليل خلاف تفصيل الإنزال.',
    'book': 'كتاب بلا كتابة مقروءة؛ نصوص الأدلة تعرض منفصلة بحروف المصدر المحفوظ.',
    'mountain': 'جبل رمزي؛ لا يصوّر الله سبحانه أو كيفية التكليم أو التجلي.',
    'hoopoe': 'الهدهد رمز للقصة؛ طيران الطائر وحده ليس معجزة مستقلة.',
}
