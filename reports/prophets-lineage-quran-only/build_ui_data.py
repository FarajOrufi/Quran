"""Create a separate UI dataset; read Quran quotations only from local XML.

Editorial descriptions below are not Quran quotations. No original or earlier
study file is overwritten. The UI dataset is selected material, not a complete
catalogue of miracles, a genealogy, or a certified chronological ordering.
"""
from pathlib import Path
import hashlib
import json
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUTPUT = HERE / 'prophets-ui-quran-only.v1.json'
VALIDATION = HERE / 'ui-data-validation.v1.json'


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def symbol(key, label, refs, note, form='object_outline'):
    return {'key': key, 'label_ar': label, 'basis_refs': refs,
            'suggested_form': form, 'editorial_note_ar': note,
            'represents_prophet': False, 'is_historical_reconstruction': False}


EVENTS = {}


def event(eid, persons, category, title, description, refs, limits, icon=None, roles=None):
    assert eid not in EVENTS
    EVENTS[eid] = {
        'id': eid, 'person_ids': persons, 'category': category,
        'title_ar': title, 'description_ar': description,
        'refs': refs, 'limits_ar': limits, 'symbol_hint': icon,
        'person_roles_ar': roles or {p: 'ترد الواقعة أو الدلالة في قصته' for p in persons},
        'allow_unqualified_person_performed_label': False,
        'textual_association': 'الاسم صريح في الأدلة أو معين من سياق القصة المتصل؛ راجع الآيات الكاملة.',
    }


event('adam-names', ['adam'], 'blessing', 'تعليم الأسماء',
      'علّم الله آدم الأسماء، ثم أنبأ آدم الملائكة بها.', ['2:31', '2:32', '2:33'],
      ['تعليم وتكريم من الله؛ لا يعرض باعتباره معجزة أظهرها آدم لقومه.', 'لا يسمي النص هنا تفاصيل قائمة الأسماء.'],
      symbol('learning_marks', 'علامات تعليم مجردة', ['2:31'], 'رمز تحريري للتعليم؛ ليس كتابًا ماديًا منصوصًا عليه ولا شكلًا محفوظًا للأسماء.', 'abstract_marks'))
event('idris-raised', ['idris'], 'blessing', 'الرفع إلى مكان علي',
      'يصف القرآن إدريس بالنبوة، ويذكر رفعه مكانًا عليًا.', ['19:56', '19:57'],
      ['لا يحدد الموضع كيفية الرفع أو مكانًا جغرافيًا أو وسيلة انتقال.', 'لا يرسم مشهد صعود جسدي اعتمادًا على هذه العبارة وحدها.'])
event('nuh-ark', ['nuh'], 'divine_rescue', 'السفينة والنجاة',
      'أمر الله نوحًا بصنع السفينة، وحُمل فيها من آمن، ويصف القرآن السفينة ذات الألواح والدسر في سياق نجاته.',
      ['11:37', '11:40', '11:41', '11:42', '11:44', '11:48', '54:9', '54:13', '54:14', '54:15'],
      ['صنع السفينة فعل بأمر الله؛ لا تسمى صناعة القارب وحدها معجزة.', 'لا يثبت هذا الملف أبعادًا أو عدد طوابق أو تصميمًا تاريخيًا للسفينة.'],
      symbol('ship', 'سفينة', ['11:37', '54:13'], 'أيقونة سفينة عامة تشير إلى القصة، دون ادعاء هيئة أثرية مطابقة.'))
event('hud-rescue', ['hud'], 'divine_rescue', 'نجاة هود ومن آمن معه',
      'أخبر القرآن بإنجاء هود والذين آمنوا معه برحمة من الله.', ['7:65', '11:58'],
      ['خبر نجاة؛ لا يعيّن هذا السجل معجزة حسية خاصة أظهرها هود.', 'لا يوضع رمز للريح بوصفها أداة كان هود يتحكم بها.'])
event('salih-camel', ['salih'], 'miracle_sign', 'الناقة آية',
      'يذكر القرآن الناقة آية لقوم صالح، ويبين أن لها شربًا ولهم شرب يوم معلوم.', ['7:73', '11:64', '26:142', '26:155'],
      ['لا تتضمن هذه الآيات وصف خروج الناقة من صخرة، فلا يضاف ذلك إلى العرض.', 'الآية من الله؛ لا تنسب إلى قدرة مستقلة لصالح.'],
      symbol('camel_water', 'الناقة وشرب الماء', ['7:73', '26:155'], 'يمكن تمثيل الصلة بأثر خف وقطرة ماء دون إعادة تمثيل الواقعة.', 'abstract_object_marks'))
event('ibrahim-fire', ['ibrahim'], 'miracle_sign', 'برد وسلام على إبراهيم',
      'في سياق إرادة قومه إحراقه، أمر الله النار أن تكون بردًا وسلامًا على إبراهيم.', ['21:68', '21:69', '21:70'],
      ['الأمر للنار من الله؛ لا يوصف إبراهيم بأنه يتحكم في النار.', 'لا تضاف مدة بقائه أو هيئة الموضع من خارج النص.'],
      symbol('flame', 'نار', ['21:68', '21:69'], 'لهب رمزي منفرد، وعنوانه يبين النجاة بأمر الله.'))
event('ibrahim-birds', ['ibrahim'], 'miracle_sign', 'إراءة إبراهيم كيف يحيي الله الموتى',
      'سأل إبراهيم أن يريه الله كيف يحيي الموتى، وجاء الجواب في سياق أربعة من الطير والجبال ودعائهن.', ['2:260'],
      ['إبراهيم سائل ومتلقي الإراءة؛ الإحياء لله.', 'لا تضاف أنواع الطير أو أسماء الجبال أو تفاصيل غير منصوصة.'],
      roles={'ibrahim': 'سائل الله ومتلقّي إراءة الإحياء'} )
event('lut-rescue', ['lut'], 'divine_rescue', 'إنجاء لوط وأهله',
      'أخبر القرآن بإنجاء لوط وأهله، مع استثناء امرأته في القصة.', ['29:33', '37:133', '37:134', '37:135'],
      ['خبر نجاة في القصة؛ لا يثبت هنا رمز معجزة حسية يؤديها لوط.', 'لا تضاف أسماء أفراد أهله.'])
event('ismail-foundations', ['ismail', 'ibrahim'], 'event', 'رفع قواعد البيت',
      'يذكر القرآن إبراهيم وإسماعيل وهما يرفعان القواعد من البيت ويدعوان الله بقبول العمل.', ['2:127'],
      ['عمل وعبادة، لا معجزة مستقلة لإسماعيل.', 'الرمز لا يقرر شكل البيت أو أبعاده في ذلك الزمن.'],
      symbol('foundation', 'قواعد بناء', ['2:127'], 'خطوط قواعد بناء مجردة تشير إلى العمل المشترك.'))
event('ishaq-announced', ['ishaq', 'ibrahim'], 'blessing', 'البشارة بإسحاق',
      'بُشرت امرأة إبراهيم بإسحاق، وذكرت كبرها وكبر زوجها، وجاء في البشارة يعقوب من وراء إسحاق.',
      ['11:69', '11:71', '11:72', '11:73', '37:112'],
      ['بشارة ونعمة في سياق الأسرة؛ ليست فعل معجزة قام به إسحاق.', 'لا يذكر النص هنا اسم الأم الشخصي.'],
      roles={'ishaq': 'المبشَّر بمولده', 'ibrahim': 'صاحب البشارة وزوج المرأة المخاطبة'})
event('yusuf-shirt-sight', ['yusuf', 'yaqub'], 'miracle_sign', 'القميص وعودة البصر',
      'أمر يوسف بإرسال قميصه إلى أبيه، ثم أخبر القرآن بارتداد بصر الأب عند إلقائه على وجهه؛ ويتعين يعقوب من سياق القصة.',
      ['12:68', '12:84', '12:93', '12:94', '12:96'],
      ['الحدث مرتبط بيوسف ويعقوب؛ لا يقدم كمعجزتين مستقلتين متكررتين.', 'لا يعمم منه أثر شفاء لكل قميص أو جسم، ولا تصاغ وصفة علاجية.'],
      symbol('shirt', 'قميص', ['12:93', '12:96'], 'أيقونة قميص دون شخص يرتديه؛ لا تدعي لونًا أو شكلًا تاريخيًا محددًا.'),
      roles={'yusuf': 'صاحب القميص والآمر بإرساله', 'yaqub': 'الأب الذي ارتد بصيرًا في سياق القصة'})
event('yusuf-interpretation', ['yusuf'], 'blessing', 'تعليم تأويل الأحاديث',
      'جاء في خطاب أبي يوسف له أن ربه يجتبيه ويعلمه من تأويل الأحاديث.', ['12:4', '12:6'],
      ['وصف تعليم واجتباء في الخطاب، ولا يستعمل لإسناد علم الغيب المطلق إلى يوسف.'])
event('shuayb-measures', ['shuayb'], 'teaching', 'الوفاء بالكيل والميزان',
      'دعا شعيب قومه إلى عبادة الله والوفاء بالكيل والميزان وعدم بخس الناس أشياءهم.', ['7:85'],
      ['المضمون من دعوته وتعليمه؛ الميزان رمز للموضوع، لا رمز معجزة حسية.'],
      symbol('scales', 'ميزان', ['7:85'], 'ميزان مجرد يرافق تصنيف «من دعوته»، ولا يعرض تحت تسمية معجزة.'))
event('ayyub-relief', ['ayyub'], 'miracle_sign', 'كشف الضر والمغتسل والشراب',
      'دعا أيوب ربه لكشف الضر، وجاء أمره في سورة ص بالمغتسل البارد والشراب، مع ذكر الرحمة وإيتائه أهله.',
      ['21:83', '21:84', '38:41', '38:42', '38:43'],
      ['لا يحدد الملف اسم المرض أو مدة البلاء أو وصف الجسد.', 'يرمز الماء إلى المغتسل والشراب في القصة، لا إلى علاج عام مضمون.'],
      symbol('water_ripples', 'ماء ومغتسل', ['38:42'], 'قطرة وحلقات ماء مجردة، دون جسد أو مشهد مرض.'))
event('musa-staff', ['musa'], 'miracle_sign', 'العصا التي صارت حية',
      'أمر الله موسى بإلقاء عصاه، فإذا هي حية تسعى، ثم أمره بأخذها وأخبر بإعادتها سيرتها الأولى.',
      ['20:17', '20:18', '20:19', '20:20', '20:21', '20:23'],
      ['التحول آية بأمر الله، وليس قدرة مستقلة لموسى.', 'لا يستعمل رمز العصا للدلالة على سحر.'],
      symbol('staff', 'عصا', ['20:18', '20:20'], 'عصا منفردة دون يد أو هيئة بشرية.'))
event('musa-hand', ['musa'], 'miracle_sign', 'اليد البيضاء آية أخرى',
      'أخبر الله موسى بخروج يده بيضاء من غير سوء، ووصفها بأنها آية أخرى.', ['20:17', '20:22', '20:23'],
      ['لا تفسر على أنها مرض أو إصابة.', 'لا يقترح هذا الملف رسم عضو من جسد النبي.'])
event('musa-sea', ['musa'], 'miracle_sign', 'انفلاق البحر',
      'أوحى الله إلى موسى بضرب البحر بعصاه فانفلق، ثم أنجى موسى ومن معه.', ['26:61', '26:62', '26:63', '26:64', '26:65', '26:66'],
      ['الانفلاق والإنجاء بأمر الله.', 'لا يحدد الملف اسم البحر أو موضع العبور الجغرافي.'],
      symbol('parted_waves', 'موجتان بينهما ممر', ['26:63'], 'رسم خطي مجرد للبحر المنفلق، دون مشهد أشخاص.'))
event('musa-water', ['musa'], 'miracle_sign', 'انفجار العيون من الحجر',
      'استسقى موسى لقومه، فأمره الله بضرب الحجر بعصاه، فانفجرت منه اثنتا عشرة عينًا.', ['2:60'],
      ['لا يحدد النص هنا شكل الحجر أو موقعه، ولا يضاف رسم لأثر تاريخي بعينه.'],
      symbol('rock_springs', 'حجر وعيون ماء', ['2:60'], 'حجر وماء برمز مجرد، دون ادعاء إعادة بناء الحجر.'))
event('musa-harun-furqan', ['musa', 'harun'], 'blessing', 'إيتاء الفرقان والضياء والذكر',
      'أخبر القرآن بإيتاء موسى وهارون الفرقان والضياء والذكر للمتقين.', ['21:48'],
      ['نعمة مشتركة؛ لا تجعل معجزة حسية فردية لهارون.', 'رمز الكتاب تحريري، وليس وصفًا لشكل كتاب مادي في الآية.'],
      symbol('open_book', 'كتاب مفتوح', ['21:48'], 'رمز تحريري للفرقان والذكر؛ دون كتابة مولدة توهم أنها نص منزل.'))
event('dawud-iron', ['dawud'], 'miracle_sign', 'إلانة الحديد',
      'يذكر القرآن فضل الله على داود وإلانة الحديد له، ثم أمره بصنع السابغات وإحكام السرد.', ['34:10', '34:11'],
      ['لا يحدد النص في هاتين الآيتين كيفية الإلانة أو أدواتها.', 'لا تنسب الإلانة إلى قدرة مستقلة عن الله.'],
      symbol('bent_metal', 'شريط حديد منحني', ['34:10'], 'قطعة معدن مجردة تشير إلى الإلانة، وليست وصفًا تقنيًا لكيفيتها.'))
event('dawud-glorification', ['dawud'], 'miracle_sign', 'الجبال والطير مع داود',
      'سخر الله مع داود الجبال يسبحن والطير، وذكر فضل ذلك عليه.', ['21:79', '34:10'],
      ['لا تضاف كيفية صوتية أو لحن معين لتسبيح الجبال والطير.'],
      symbol('mountain_lines', 'خطوط جبال', ['21:79'], 'جبال مجردة دون تجسيد داود أو محاكاة التسبيح بصوت مخترع.'))
event('sulayman-wind', ['sulayman'], 'miracle_sign', 'تسخير الريح',
      'ذكر القرآن الريح لسليمان تجري بأمره، وبيّن غدوها ورواحها في سورة سبأ.', ['21:81', '34:12'],
      ['التسخير نعمة من الله، وليس سلطة مستقلة عن الله.', 'لا يضاف بساط أو وسيلة طيران لم تذكرها هذه الآيات.'],
      symbol('wind_lines', 'خطوط ريح', ['21:81', '34:12'], 'خطوط ريح مجردة، وليست الرمز الرئيسي المختار للبطاقة.'))
event('sulayman-hoopoe', ['sulayman'], 'blessing', 'منطق الطير وخبر الهدهد',
      'أخبر سليمان بتعليمه منطق الطير، وتفقد الهدهد، ثم جاءه الهدهد بخبر من سبأ، وأرسله سليمان بكتابه.',
      ['27:16', '27:17', '27:20', '27:21', '27:22', '27:23', '27:27', '27:28'],
      ['المثبت تعليم منطق الطير وقصة الهدهد؛ لا تعمم العبارة إلى معرفة لغات جميع الحيوانات بلا نص خاص.',
       'الهدهد رمز مرتبط بالقصة والنعمة، وليس كل فعل له معجزة مستقلة.',
       'الرسم أيقونة رمزية للطائر، لا وصف لشكل الهدهد الفرد الذي في القصة.'],
      symbol('hoopoe', 'الهدهد', ['27:16', '27:20', '27:22', '27:28'],
             'الرمز الرئيسي لسليمان باختيار المستخدم بين الهدهد والنملة: أيقونة خطية مبسطة للهدهد، دون تمثيل النبي.', 'symbolic_bird_outline'),
      roles={'sulayman': 'المعلَّم منطق الطير والمخاطِب للهدهد والمتلقي لخبره'})
event('sulayman-ant', ['sulayman'], 'blessing', 'فهم قول النملة',
      'ذكر القرآن قول نملة في وادي النمل، وتبسّم سليمان من قولها ودعاءه بشكر نعمة الله.', ['27:18', '27:19'],
      ['واقعة قول النملة واستجابة سليمان له ثابتة في القصة؛ لا تعمم إلى كل نوع حيوان.',
       'تبقى واقعة إضافية؛ الهدهد هو الرمز الرئيسي المختار.'],
      symbol('ant', 'النملة', ['27:18', '27:19'], 'بديل رمزي اختياري في تفاصيل القصة، وليس الرمز الرئيسي للبطاقة.', 'symbolic_insect_outline'))
event('sulayman-jinn', ['sulayman'], 'blessing', 'عمل الجن بإذن الله',
      'ذكر القرآن أن من الجن من يعمل بين يدي سليمان بإذن ربه.', ['34:12'],
      ['لا يقترح رسم الجن أو وصف هيئاتهم.', 'لا تُنسب هذه النعمة إلى قوة مستقلة عن إذن الله.'])
event('sulayman-throne', ['sulayman'], 'miracle_sign', 'إحضار العرش إلى مجلس سليمان',
      'طلب سليمان إحضار العرش، وعرض عفريت من الجن الإتيان به، ثم قال الذي عنده علم من الكتاب إنه يأتي به قبل ارتداد الطرف؛ ورآه سليمان مستقرًا عنده.',
      ['27:38', '27:39', '27:40'],
      ['لا تنسب عملية الإحضار إلى أن سليمان نفذها بنفسه.', 'لا يذكر النص اسم الذي عنده علم من الكتاب؛ فلا يسمى من خارج القرآن.',
       'لا يساوى صاحب العلم بالعفريت لمجرد تعاقب القولين.'],
      symbol('empty_throne', 'عرش خالٍ', ['27:38', '27:40'], 'رمز عرش عام دون شخص أو تفاصيل زخرفية مدعاة.'),
      roles={'sulayman': 'طالب الإحضار وشاهد العرش المستقر؛ النص يذكر قائلًا آخر عنده علم من الكتاب'})
event('ilyas-call', ['ilyas'], 'teaching', 'الدعوة إلى عبادة الله',
      'إلياس من المرسلين؛ دعا قومه إلى التقوى وعبادة الله وترك دعاء بعل.', ['37:123', '37:124', '37:125', '37:126'],
      ['لا يقدم هذا السجل قصة معجزة حسية خاصة لإلياس.', 'لا يرسم بعل أو مشهد تعبده.'])
event('yunus-rescue', ['yunus'], 'divine_rescue', 'النجاة بعد التقام الحوت',
      'التقم الحوت يونس، ثم يذكر القرآن نبذه بالعراء وهو سقيم بعد خبر تسبيحه.',
      ['37:139', '37:140', '37:141', '37:142', '37:143', '37:144', '37:145'],
      ['لا تحدد الآيات هنا نوع الحوت أو مدة البقاء في بطنه.', 'هذه نجاة بأمر الله، لا قدرة ليونس على التحكم بالحوت.'],
      symbol('sea_waves', 'أمواج البحر', ['37:140', '37:142'], 'رمز للمشهد البحري؛ لا يحدد نوع الحوت أو هيئته.'))
event('yunus-gourd', ['yunus'], 'blessing', 'شجرة من يقطين',
      'ذكر القرآن إنبات شجرة من يقطين على يونس بعد نبذه بالعراء وهو سقيم.', ['37:139', '37:145', '37:146'],
      ['نعمة في سياق النجاة، وليست معجزة أداها يونس لقومه.', 'لا يستنتج وصف علاجي أو نوع نبات تفصيلي يتجاوز تسمية اليقطين.'],
      symbol('gourd_leaf', 'ورقة يقطين', ['37:146'], 'نبات رمزي يشير إلى لفظ اليقطين، دون ادعاء رسم العينة التاريخية.', 'plant_outline'))
event('zakariya-yahya-birth', ['zakariya', 'yahya'], 'blessing', 'البشارة بيحيى',
      'دعا زكريا بذرية طيبة، فبُشر بغلام اسمه يحيى، مع ذكر كبره وعقر امرأته.', ['3:38', '3:39', '3:40', '19:7', '19:8', '19:9'],
      ['بشارة ونعمة على الأسرة؛ لا تعرض كفعل معجزة قام به يحيى.', 'لا يذكر النص في هذه الآيات الاسم الشخصي لزوج زكريا.'],
      roles={'zakariya': 'الداعي والمبشَّر بالغلام', 'yahya': 'الغلام المبشَّر به باسمه'})
event('zakariya-sign', ['zakariya'], 'miracle_sign', 'آية زكريا في سياق البشارة',
      'سأل زكريا آية، فجاء ذكر عدم كلامه الناس ثلاثة أيام إلا رمزًا في آل عمران، وثلاث ليال وهو سوي في مريم.',
      ['3:38', '3:39', '3:40', '3:41', '19:7', '19:8', '19:9', '19:10'],
      ['تُحفظ صيغتا الأيام والليالي كما وردتا؛ لا تعدلان في الاقتباس لتوحيد الصياغة.',
       'لا توصف الآية بمرض أو إصابة، ولا يجعل الرمز عجزًا عن ذكر الله.'],
      symbol('three_marks', 'ثلاث علامات زمنية', ['3:41', '19:10'], 'ثلاث شرطات مجردة مع عنوان يفسرها؛ ليست تقويمًا تاريخيًا أو تاريخ ميلاد.', 'abstract_marks'),
      roles={'zakariya': 'سائل الآية ومتلقيها'})
event('yahya-childhood', ['yahya'], 'blessing', 'إيتاء الحكم صبيًا',
      'خوطب يحيى بأخذ الكتاب بقوة، وذكر القرآن إيتاءه الحكم صبيًا.', ['19:12'],
      ['إيتاء ونعمة؛ لا يفترض منها عرض معجزة حسية مستقلة لقومه.', 'لا يحدد النص في هذه الآية عمرًا عدديًا.'],
      symbol('open_book', 'كتاب مفتوح', ['19:12'], 'رمز لأخذ الكتاب، دون تصوير يحيى طفلًا.'))
event('isa-cradle', ['isa'], 'miracle_sign', 'الكلام في المهد',
      'تكلم عيسى في سياق المهد معلنًا عبوديته لله وإيتاءه الكتاب والنبوة، وذكر الله هذه النعمة عليه.',
      ['19:29', '19:30', '19:34', '5:110'],
      ['عيسى عبد الله كما يصرح كلامه؛ لا تحول الآية إلى دلالة ألوهية.', 'لا تضاف هيئة مهد تاريخية أو صورة طفل.'],
      symbol('empty_cradle', 'مهد خالٍ', ['19:29', '5:110'], 'مهد رمزي دون طفل أو هيئة بشرية.'))
event('isa-clay-bird', ['isa'], 'miracle_sign', 'الطين الذي يصير طيرًا بإذن الله',
      'ذكر القرآن أن عيسى يخلق من الطين كهيئة الطير وينفخ فيه فيكون طيرًا بإذن الله.', ['3:49', '5:110'],
      ['يبقى قيد إذن الله ظاهرًا في العنوان أو الوصف.', 'لا يحدد النص هنا نوع الطير ولا يضيف أعدادًا أو أسماء.'])
event('isa-healing', ['isa'], 'miracle_sign', 'إبراء الأكمه والأبرص بإذن الله',
      'ذكر القرآن إبراء عيسى الأكمه والأبرص بإذن الله.', ['3:49', '5:110'],
      ['لا يحذف قيد إذن الله.', 'لا يتوسع الوصف إلى شفاء كل مرض أو توصية علاجية معاصرة.'])
event('isa-dead', ['isa'], 'miracle_sign', 'إحياء الموتى بإذن الله',
      'ذكر القرآن إحياء عيسى الموتى وإخراجهم بإذن الله.', ['3:49', '5:110'],
      ['لا يحذف قيد إذن الله، ولا ينسب الإحياء إلى قدرة إلهية مستقلة لعيسى.', 'لا تضاف أسماء الموتى أو عددهم أو مشاهد أجساد.'])
event('isa-food', ['isa'], 'miracle_sign', 'الإخبار بالطعام والمدخر في البيوت',
      'جاء في خطاب عيسى الإخبار بما يأكل المخاطبون وما يدخرونه في بيوتهم، في سياق الآية من ربهم.', ['3:45', '3:49'],
      ['لا يعمم الخبر إلى علم الغيب المطلق.', 'يحفظ ارتباط الخبر بالمخاطبين والطعام والمدخر المذكور في الآية.'])
event('muhammad-quran', ['muhammad'], 'miracle_sign', 'القرآن المنزل والتحدي بالإتيان بمثله',
      'يسمي القرآن محمدًا في خبر ما نزل عليه، ويذكر إنزال الكتاب والتحدي بالإتيان بمثل القرآن أو بسورة من مثله.',
      ['47:2', '29:50', '29:51', '17:88', '2:23'],
      ['تسمية هذا الباب إعجازًا توصيف تحريري للدليل والتحدي؛ ليست كلمة معجزة اقتباسًا من هذه الآيات.',
       'لا تضاف دعاوى إعجاز عددي أو علمي أو معجزات من خارج القرآن.', 'شكل الكتاب في الرمز تحريري وليس صورة نسخة تاريخية بعينها.'],
      symbol('open_book', 'القرآن المنزل', ['47:2', '29:51', '17:88'], 'كتاب مفتوح مجرد؛ النص القرآني يعرض منفصلًا من الحقل المحقق.'))


# id, display name, brief, brief refs, status key, status refs, selected highlights,
# primary highlight for the icon, limits. Sequence is editorial, not a timeline.
CARDS = [
    ('adam', 'آدم', 'علّم الله آدم الأسماء، ويذكر القرآن اصطفاءه واجتباءه.', ['2:31', '3:33', '20:122'], 'election_and_guidance', ['3:33', '20:122'], ['adam-names'], 'adam-names', ['لا ترد في آياته عبارة فردية تصفه بلفظ نبي؛ يحفظ هذا الفرق في نوع الدليل.']),
    ('idris', 'إدريس', 'وُصف إدريس بالصديقية والنبوة، وذكر القرآن رفعه مكانًا عليًا.', ['19:56', '19:57'], 'explicit_prophet', ['19:56'], ['idris-raised'], None, ['لم تدرج لهذا الاسم معجزة حسية خاصة أو رمزها في هذا الإصدار.']),
    ('nuh', 'نوح', 'رسول دعا قومه، وأمره الله بصنع السفينة ونجاه ومن آمن معه.', ['7:59', '11:37', '11:40', '11:48'], 'explicit_messenger', ['7:59'], ['nuh-ark'], 'nuh-ark', []),
    ('hud', 'هود', 'أُرسل هود إلى عاد، ودعا قومه لعبادة الله، ونجاه الله والذين آمنوا معه.', ['7:65', '11:58'], 'explicit_messenger_in_connected_passage', ['26:124', '26:125'], ['hud-rescue'], None, ['لا معجزة حسية خاصة أو رمز معجزة مثبت في المادة المختارة.']),
    ('salih', 'صالح', 'أُرسل صالح إلى ثمود، وذكر القرآن الناقة آية لقومه.', ['7:73'], 'explicit_messenger_in_connected_passage', ['26:142', '26:143'], ['salih-camel'], 'salih-camel', []),
    ('ibrahim', 'إبراهيم', 'نبي، يذكر القرآن جعل النار بردًا وسلامًا عليه، وسؤاله ربه أن يريه كيف يحيي الموتى.', ['19:41', '21:69', '2:260'], 'explicit_prophet', ['19:41'], ['ibrahim-fire', 'ibrahim-birds', 'ismail-foundations', 'ishaq-announced'], 'ibrahim-fire', []),
    ('lut', 'لوط', 'رسول يخبر القرآن بإنجائه وأهله، مع استثناء امرأته في القصة.', ['37:133', '29:33'], 'explicit_messenger', ['37:133'], ['lut-rescue'], None, ['لا يثبت هذا الإصدار رمز معجزة حسية يؤديها لوط.']),
    ('ismail', 'إسماعيل', 'رسول نبي صادق الوعد، شارك إبراهيم في رفع قواعد البيت، وكان يأمر أهله بالصلاة والزكاة.', ['19:54', '19:55', '2:127'], 'explicit_messenger_and_prophet', ['19:54'], ['ismail-foundations'], 'ismail-foundations', ['رفع القواعد حدث وعمل؛ لا يصنف هنا معجزة.', 'لا يعين الغلام في قصة الذبح باسمه في تلك الآيات؛ فلا يختار منها رمز ذبح خاص بإسماعيل.']),
    ('ishaq', 'إسحاق', 'نبي بُشرت به أسرة إبراهيم، وجاء ذكر يعقوب من ورائه في البشارة.', ['37:112', '11:69', '11:71', '11:72'], 'explicit_prophet', ['37:112'], ['ishaq-announced'], None, ['البشارة بمولده ليست معجزة أداها إسحاق.']),
    ('yaqub', 'يعقوب', 'نبي يذكره يوسف من آبائه، وتعرض سورة يوسف حزن الأب على يوسف ثم ارتداد بصره في سياق القميص.', ['19:49', '12:38', '12:68', '12:84', '12:93', '12:96'], 'explicit_prophet_in_connected_passage', ['19:49'], ['yusuf-shirt-sight'], 'yusuf-shirt-sight', ['القميص واقعة مشتركة في قصتي يوسف وأبيه؛ لا يتكرر كحدثين مستقلين.']),
    ('yusuf', 'يوسف', 'نبي يذكر القرآن قصته مع أبيه وإخوته، وتعليمه من تأويل الأحاديث.', ['6:84', '6:89', '12:6', '12:7'], 'collective_prophetic_context', ['6:84', '6:89'], ['yusuf-shirt-sight', 'yusuf-interpretation'], 'yusuf-shirt-sight', []),
    ('shuayb', 'شعيب', 'رسول دعا قومه إلى عبادة الله والوفاء بالكيل والميزان.', ['26:177', '26:178', '7:85'], 'explicit_messenger_in_connected_passage', ['26:177', '26:178'], ['shuayb-measures'], 'shuayb-measures', ['الميزان رمز لمضمون دعوته، لا لمعجزة حسية.']),
    ('ayyub', 'أيوب', 'نبي ذكر القرآن دعاءه عند الضر واستجابة الله وكشف ضره.', ['6:84', '6:89', '21:83', '21:84'], 'collective_prophetic_context', ['6:84', '6:89'], ['ayyub-relief'], 'ayyub-relief', []),
    ('dhul_kifl', 'ذو الكفل', 'ذكره القرآن مع الصابرين والصالحين والأخيار.', ['21:85', '21:86', '38:48'], 'virtue_context_without_individual_prophetic_label', ['21:85', '21:86', '38:48'], [], None, ['لا يصرح موضعا تسميته عليه منفردًا بلفظ نبي أو رسول.', 'لا توجد قصة معجزة خاصة مدرجة له؛ تبقى الحقول الخاصة بها خالية.']),
    ('musa', 'موسى', 'رسول نبي، أيده الله بالآيات، ومنها العصا وانفلاق البحر.', ['19:51', '20:17', '20:20', '20:23', '26:63'], 'explicit_messenger_and_prophet', ['19:51'], ['musa-staff', 'musa-hand', 'musa-sea', 'musa-water', 'musa-harun-furqan'], 'musa-staff', []),
    ('harun', 'هارون', 'نبي وأخو موسى؛ وذكر القرآن إيتاءهما الفرقان والضياء والذكر.', ['19:53', '20:30', '21:48'], 'explicit_prophet', ['19:53'], ['musa-harun-furqan'], 'musa-harun-furqan', ['لا تنسب آيات العصا واليد إلى هارون كأفعال فردية له.', 'رمز الكتاب هنا لنعمة مشتركة، لا لمعجزة حسية مستقلة.']),
    ('dawud', 'داود', 'نبي آتاه الله زبورًا، وألان له الحديد وسخر معه الجبال والطير.', ['6:84', '6:89', '4:163', '34:10', '21:79'], 'collective_prophetic_context', ['6:84', '6:89'], ['dawud-iron', 'dawud-glorification'], 'dawud-iron', []),
    ('sulayman', 'سليمان', 'نبي آتاه الله فهمًا وعلمًا، وسخر له الريح، وذكر تعليمه منطق الطير وقصته مع الهدهد والنملة.', ['4:163', '21:79', '21:81', '27:16', '27:18', '27:19', '27:20', '27:22'], 'collective_prophetic_context', ['6:84', '6:89'], ['sulayman-hoopoe', 'sulayman-ant', 'sulayman-wind', 'sulayman-jinn', 'sulayman-throne'], 'sulayman-hoopoe', ['الهدهد هو الرمز الرئيسي المختار بعد توجيه المستخدم، والنملة واقعة إضافية موثقة.', 'لا تعمم صلة الطير والنملة إلى معرفة لغات جميع الحيوانات.']),
    ('ilyas', 'إلياس', 'رسول دعا قومه إلى التقوى وعبادة الله وترك دعاء بعل.', ['37:123', '37:124', '37:125', '37:126'], 'explicit_messenger', ['37:123'], ['ilyas-call'], None, ['لا تتضمن المادة المختارة قصة معجزة حسية خاصة له.']),
    ('alyasa', 'اليسع', 'ورد في سياق الأسماء التي أُوتيت النبوة، ووصف مع المذكورين بأنه من الأخيار.', ['6:86', '6:89', '38:48'], 'collective_prophetic_context', ['6:86', '6:89'], [], None, ['لا توجد قصة معجزة خاصة مدرجة له؛ تبقى حقولها خالية.']),
    ('yunus', 'يونس', 'رسول ذكر القرآن التقام الحوت له ثم نبذه بالعراء وإنبات شجرة من يقطين عليه.', ['37:139', '37:142', '37:145', '37:146'], 'explicit_messenger', ['37:139'], ['yunus-rescue', 'yunus-gourd'], 'yunus-rescue', ['رمز الموج يشير إلى القصة والنجاة، ولا يحدد نوع الحوت.']),
    ('zakariya', 'زكريا', 'دعا بذرية طيبة فبُشر بيحيى، وجعل الله له آية في سياق البشارة.', ['3:38', '3:39', '3:40', '3:41', '19:7'], 'collective_prophetic_context', ['6:85', '6:89'], ['zakariya-yahya-birth', 'zakariya-sign'], 'zakariya-sign', []),
    ('yahya', 'يحيى', 'نبي بُشر به زكريا، وآتاه الله الحكم صبيًا.', ['3:39', '19:7', '19:12'], 'explicit_prophet', ['3:39'], ['zakariya-yahya-birth', 'yahya-childhood'], 'yahya-childhood', ['رمز الكتاب يخص النعمة المذكورة؛ لا يعني إثبات معجزة حسية فردية.']),
    ('isa', 'عيسى', 'عيسى ابن مريم، نبي ورسول، أيده الله بآيات منها الكلام في المهد والشفاء وإحياء الموتى بإذنه.', ['19:30', '19:34', '4:171', '5:110'], 'explicit_messenger_and_prophet_in_connected_passages', ['19:30', '19:34', '4:171'], ['isa-cradle', 'isa-clay-bird', 'isa-healing', 'isa-dead', 'isa-food'], 'isa-cradle', ['تظل عبارة بإذن الله ملازمة لأوصاف الآيات التي قيدها النص بذلك.']),
    ('muhammad', 'محمد', 'رسول الله وخاتم النبيين؛ أنزل الله عليه الكتاب، وفي القرآن التحدي بالإتيان بمثله.', ['33:40', '47:2', '17:88'], 'explicit_messenger_and_seal_of_prophets', ['33:40'], ['muhammad-quran'], 'muhammad-quran', []),
]


def main():
    previous_files = [HERE / n for n in ['PROPHETS-LINEAGE-QURAN-ONLY-AR.md', 'relations.json',
                      'evidence.json', 'name-index.json', 'validation.json', 'report-template.md',
                      'build_report.py', 'README.md']]
    before = {str(p.relative_to(ROOT)): digest(p.read_bytes()) for p in previous_files}
    subprocess.run([sys.executable, str(ROOT / 'tools/verify_project.py')], cwd=ROOT, check=True)
    xml_raw = (ROOT / 'data/quran-hafs-uthmani.xml').read_bytes()
    md_raw = (ROOT / 'data/quran-hafs-uthmani.md').read_bytes()
    source_hashes = {'data/quran-hafs-uthmani.xml': digest(xml_raw),
                     'data/quran-hafs-uthmani.md': digest(md_raw)}
    md = md_raw.decode('utf-8', errors='strict')
    chapters = ET.fromstring(xml_raw)
    verses = {f"{int(s.attrib['index'])}:{int(a.attrib['index'])}": a.attrib['text']
              for s in chapters for a in s}
    chapter_names = {int(s.attrib['index']): s.attrib['name'] for s in chapters}
    md_verses = {f'{int(s)}:{int(a)}': t for s, a, t in
                 re.findall(r'^### ([0-9]+):([0-9]+)\n\n([^\n]+)\n', md, re.M)}
    assert len(verses) == 6236 and verses == md_verses
    old_profiles = json.loads((HERE / 'relations.json').read_text(encoding='utf-8'))['profiles']
    assert [c[1] for c in CARDS] == [p['name'] for p in old_profiles]
    ids = {c[0] for c in CARDS}
    categories = {
        'miracle_sign': {'label_ar': 'آية / حدث خارق', 'explanation_ar': 'تصنيف تحريري لآية خاصة أو حدث خارق يصفه النص؛ لا يعني أن لفظ معجزة ورد في كل دليل أو أن النبي أحدثه مستقلاً.'},
        'divine_rescue': {'label_ar': 'نجاة بأمر الله', 'explanation_ar': 'إنجاء يذكره القرآن في القصة؛ لا يسوى تلقائيًا بمعجزة حسية أداها النبي.'},
        'blessing': {'label_ar': 'نعمة أو إيتاء أو بشارة', 'explanation_ar': 'تعليم أو إيتاء أو رفع أو بشارة؛ لا يعرض كل عنصر منها كمعجزة منفصلة.'},
        'event': {'label_ar': 'حدث في القصة', 'explanation_ar': 'عمل أو حدث مذكور؛ لا يدعى أنه خارق بمجرد ارتباطه بنبي.'},
        'teaching': {'label_ar': 'من دعوته', 'explanation_ar': 'مضمون الدعوة أو التعليم، وليس معجزة حسية.'},
    }
    cards = []
    for index, (pid, name, brief, refs, status, status_refs, selected, primary, limits) in enumerate(CARDS, 1):
        assert all(x in EVENTS and pid in EVENTS[x]['person_ids'] for x in selected)
        assert primary is None or primary in selected
        primary_event = EVENTS[primary] if primary else None
        icon = dict(primary_event['symbol_hint']) if primary_event and primary_event['symbol_hint'] else None
        if icon:
            icon.update({'event_id': primary, 'event_category': primary_event['category'],
                         'category_label_ar': categories[primary_event['category']]['label_ar'],
                         'requires_category_label': True})
        cards.append({
            'id': pid, 'name_ar': name, 'honorific_ar': 'ﷺ' if pid == 'muhammad' else 'عليه السلام',
            'display_order': index, 'brief_ar': brief, 'brief_refs': refs,
            'prophetic_status': {'key': status, 'refs': status_refs,
                                'requires_visible_qualification': pid in {'adam', 'dhul_kifl'},
                                'qualification_ar': limits[0] if pid in {'adam', 'dhul_kifl'} else None},
            'highlight_ids': selected,
            'miracle_ids': [x for x in selected if EVENTS[x]['category'] == 'miracle_sign'],
            'primary_highlight_id': primary, 'symbol_hint': icon, 'limits_ar': limits,
            'lineage_study': {'report_file': 'PROPHETS-LINEAGE-QURAN-ONLY-AR.md',
                              'profile_id': old_profiles[index - 1]['id'],
                              'relations_file': 'relations.json'},
        })
    for e in EVENTS.values():
        assert e['category'] in categories and set(e['person_ids']).issubset(ids)
        e['category_label_ar'] = categories[e['category']]['label_ar']

    refset = {'61:6'}
    for c in cards:
        refset.update(c['brief_refs'])
        refset.update(c['prophetic_status']['refs'])
    for e in EVENTS.values():
        refset.update(e['refs'])
        if e['symbol_hint']:
            refset.update(e['symbol_hint']['basis_refs'])
            assert set(e['symbol_hint']['basis_refs']).issubset(set(e['refs']))
    evidence = {}
    for ref in sorted(refset, key=lambda r: tuple(map(int, r.split(':')))):
        assert ref in verses
        s, a = map(int, ref.split(':'))
        text = verses[ref]
        assert text == md_verses[ref]
        evidence[ref] = {'reference': ref, 'sura': s, 'aya': a,
                         'sura_name_ar': chapter_names[s],
                         'label_ar': f'{chapter_names[s]} {s}:{a}',
                         'text': text, 'sha256_utf8': digest(text.encode('utf-8')),
                         'quotation_scope': 'complete_verse', 'source': 'local_xml_verbatim'}
    license_text = md.split('```text\n', 1)[1].rsplit('```', 1)[0]
    data = {
        'schema_version': '1.0', 'dataset_id': 'prophets-ui-quran-only-v1',
        'date': '2026-12-11', 'language': 'ar', 'direction': 'rtl',
        'title_ar': 'آيات ودلالات مختارة مرتبطة بالأنبياء المذكورين في القرآن',
        'scope_ar': 'مادة منتقاة للعرض من القرآن وحده؛ ليست حصرًا لجميع المعجزات أو كل الآيات المرتبطة بكل اسم. لا حديث أو تفسير أو تاريخ خارجي.',
        'coverage_ar': '25 بطاقة رئيسية وفق ضوابط الدراسة، مع اسم أحمد في حقل إضافي؛ عدد البطاقات تنظيمي وليس حصرًا قرآنيًا عدديًا أو عدد أشخاص مستقلين مصرحًا به في آية.',
        'source_hashes': source_hashes,
        'editorial_order': {
            'kind': 'editorial_narrative', 'label_ar': 'ترتيب عرض تحريري من آدم إلى محمد ﷺ',
            'is_genealogy': False, 'is_verified_chronology': False, 'dates': None,
            'note_ar': 'مواضع البطاقات تسهل السرد، ولا تثبت تعاقب كل نبيين أو تزامنهما. لا تستخدم أرقام العرض كتواريخ أو أجيال نسب.',
            'ids': [c['id'] for c in cards],
        },
        'categories': categories, 'cards': cards, 'events': EVENTS,
        'additional_designations': [
            {'name_ar': 'أحمد', 'refs': ['61:6'], 'brief_ar': 'اسم رسول يبشر به عيسى في الآية.',
             'independent_card': False, 'miracle_ids': [], 'symbol_hint': None,
             'identity_note_ar': 'يحفظ الاسم القرآني دون إنشاء شخص إضافي أو سلسلة نسب على أساس اختلاف التسمية. لم يحتج هذا الإصدار لحسم هوية الاسمين في حقل بيانات إضافي.'},
        ],
        'evidence_by_ref': evidence,
        'ui_use': {
            'recommended_section_label_ar': 'آيات ودلالات من قصته',
            'display_category_for_each_event': True,
            'empty_miracle_ids_mean_ar': 'لم يدرج في المادة المختارة دليل معجزة خاصة لهذا الاسم؛ لا تعني نفي كل ما قد يثبت في بحث آخر.',
            'null_symbol_means_ar': 'لا رمز محدد معتمد في هذه المادة؛ تعرض البطاقة بلا رمز أو بعنصر زخرفي محايد لا يسمى معجزة.',
            'show_qualification_for_adam_and_dhul_kifl': True,
            'shared_event_rule_ar': 'الحدث الذي يشترك فيه أكثر من اسم، مثل القميص، له معرف واحد وأدوار مختلفة؛ لا يحسب معجزات مستقلة بعدد البطاقات.',
            'symbol_rule_ar': 'الرموز اقتراحات تحريرية للأشياء والوقائع لا صور للأنبياء. اعتماد الهدهد رمزًا لسليمان تم بعد توجيه المستخدم. لا تدعي هيئة أثرية أو رسمًا دقيقًا لشيء لم يصف النص شكله.',
            'icon_keys_are_library_agnostic': True,
            'quran_text_rule_ar': 'يعرض text من evidence_by_ref كما هو، دون حذف تشكيل أو تغيير حروف أو توليد نص قرآني في رسوم. الوصف التحريري ليس اقتباسًا من القرآن.',
            'relationship_rule_ar': 'لا تحول ترتيب العرض إلى أنساب. اقرأ درجات ق1–ق4 في دراسة النسب عند استخدام relations.json.',
        },
        'review': {'technical_validation': 'PASS',
                   'editorial_status_ar': 'روجيعت الأوصاف والصلات مقابل الآيات المحلية المذكورة؛ لا ادعاء بمراجعة علمية مستقلة أو ضمان مطلق لكل استنتاج.',
                   'limitations_ar': ['التصنيف والوصف والرموز وترتيب العرض تحريرية؛ نصوص الآيات وحدها اقتباسات حرفية.',
                                      'لا تفرض معجزة لكل اسم، ولا تحذف القيود التي توضح جهة الإذن أو الفعل أو اشتراك الواقعة.',
                                      'لم تستخدم مصادر أو أبحاث خارج ملفات المشروع.']},
        'license': {'publisher': 'Tanzil Project', 'url': 'https://tanzil.net/',
                    'source_version': 'Uthmani Version 1.1',
                    'notice_verbatim': license_text},
    }
    OUTPUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
    saved = json.loads(OUTPUT.read_text(encoding='utf-8'))
    assert len(saved['cards']) == 25 and len({c['id'] for c in saved['cards']}) == 25
    assert saved['cards'][0]['id'] == 'adam' and saved['cards'][-1]['id'] == 'muhammad'
    assert all(verses[r] == e['text'] == md_verses[r] for r, e in saved['evidence_by_ref'].items())
    assert all(digest(e['text'].encode('utf-8')) == e['sha256_utf8'] for e in saved['evidence_by_ref'].values())
    assert all(set(c['brief_refs'] + c['prophetic_status']['refs']).issubset(evidence) for c in cards)
    assert all(set(e['refs']).issubset(evidence) for e in EVENTS.values())
    assert all(c['miracle_ids'] == [eid for eid in c['highlight_ids'] if EVENTS[eid]['category'] == 'miracle_sign'] for c in cards)
    assert next(c for c in cards if c['id'] == 'sulayman')['symbol_hint']['key'] == 'hoopoe'
    assert next(c for c in cards if c['id'] == 'dhul_kifl')['miracle_ids'] == []
    assert next(c for c in cards if c['id'] == 'alyasa')['symbol_hint'] is None
    assert saved['license']['notice_verbatim'] == license_text
    for path, expected in {**before, **source_hashes}.items():
        assert digest((ROOT / path).read_bytes()) == expected, f'Changed protected input: {path}'
    # Required project check again after all outputs have been written.
    subprocess.run([sys.executable, str(ROOT / 'tools/verify_project.py')], cwd=ROOT, check=True)
    validation = {
        'status': 'PASS', 'date': '2026-12-11', 'dataset': OUTPUT.name,
        'dataset_sha256': digest(OUTPUT.read_bytes()), 'builder_sha256': digest(Path(__file__).read_bytes()),
        'cards': len(cards), 'events': len(EVENTS),
        'unique_full_verse_quotations': len(evidence),
        'source_verse_fields_compared': len(verses), 'source_md_xml_differences': 0,
        'quotation_differences': 0, 'invalid_evidence_references': 0,
        'invalid_event_or_person_links': 0,
        'source_hashes': source_hashes, 'previous_study_hashes_unchanged': before,
        'earlier_study_files_modified': False, 'sources_or_data_modified': False,
        'project_verification_exit_code': 0, 'sulayman_primary_symbol': 'hoopoe',
        'empty_miracle_lists': [c['id'] for c in cards if not c['miracle_ids']],
        'null_primary_symbols': [c['id'] for c in cards if c['symbol_hint'] is None],
        'scope_ar': 'مطابقة تقنية وإحالات وبنية بيانات؛ لا شهادة علمية مستقلة على جميع الأوصاف أو التصنيفات التحريرية.',
    }
    VALIDATION.write_text(json.dumps(validation, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
    print(json.dumps({k: v for k, v in validation.items() if k not in {'previous_study_hashes_unchanged', 'source_hashes'}}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
