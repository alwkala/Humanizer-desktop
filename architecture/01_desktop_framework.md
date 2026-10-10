# إطار عمل Humanizer Desktop وتجميع Nuitka (Desktop Framework & Build Spec)

**المعرف:** ARCH-DESKTOP-01-FRAMEWORK · **التاريخ:** 2026-10-11 · **الحالة:** Approved · **الإصدار:** 1.0.0

> **الفكرة المحورية:** يوثق هذا الملف الهيكل البرمجي لتطبيق **Humanizer Desktop**، وقواعد الفصل المعماري الصارم بين المحرك الحسابي وواجهة المستخدم، وآلية التجميع المكتبي المترجم عبر **Nuitka** والتغليف بواسطة **Inno Setup**.

---

## 1. الهيكل البرمجي للمشروع (Project Structure)

`	ext
Humanizer/
├── app/                        # طبقة واجهة المستخدم وتكامل النظام (PySide6)
│   ├── main.py                 # نقطة الدخول الرئيسية للتطبيق المكتبي
│   ├── shell.py                # إدارة النافذة الرئيسية وشريط المهام
│   ├── views/                  # شاشات العرض (الرئيسية، التفعيل، الإعدادات، المقارنة)
│   ├── widgets/                # مكونات الواجهة (DropZone, MetricsGauge, ProgressBanner)
│   ├── workers/                # خيوط المعالجة الخلفية (QThread Worker Adapters)
│   └── styles/                 # قوالب QSS والخطوط والأيقونات (Modern Dark QSS)
│
├── engine/                     # المحرك الحسابي والنواة (مستقل 100% عن Qt)
│   ├── __init__.py
│   ├── naturalizer.py          # خوارزميات نحت الـ Perplexity والتحسين التكيفي
│   ├── citation_masker.py      # عزل وحماية الاستشهادات وقوانين الدولة
│   ├── text_metrics.py         # حساب الـ Burstiness ودرجة الـ AI والـ TTR
│   ├── docx_processor.py       # قراءة وتعديل مستندات Word مع الحفاظ على التنسيق
│   └── quality_gate.py         # بوابات المعايرة والجودة
│
├── platform/                   # خدمات النظام والترخيص والتحديثات
│   ├── licensing.py            # قراءة بصمة الجهاز، والتحقق من توقيع JWS/Ed25519
│   ├── updater.py              # فحص وتنزيل التحديثات الصامتة وإطلاق المثبت
│   └── storage.py              # إدارة المسارات والملفات المؤقتة والسجلات
│
├── build/                      # سكربتات التجميع والتغليف
│   ├── build_nuitka.py         # سكربت أتمتة البناء والترجمة إلى C++
│   ├── installer.iss           # سكربت Inno Setup لتوليد Setup.exe
│   └── app.manifest            # تعريف التطبيق والأيقونات ومعلومات نظام ويندوز
│
├── tests/                      # اختبارات الوحدة واختبارات الدخان
│   ├── test_engine.py          # اختبارات النواة المستقلة بدون Qt
│   ├── test_licensing.py       # اختبارات التفعيل وفترات السماح
│   └── test_ui.py              # اختبارات واجهة المستخدم (pytest-qt)
│
├── architecture/               # وثائق المعمارية المعتمدة
├── AGENTS.md                   # دستور حوكمة الوكيل
├── README.md                   # دليل المشروع
├── ROADMAP.md                  # خارطة الطريق
└── CHANGELOG.md                # سجل الإصدارات
`

---

## 2. قواعد الفصل والاعتماديات (Strict Boundary Invariants)

1. **حيادية المحرك (ngine/):**
   * يُمنع منعاً باتاً استيراد أي وحدة من PySide6 أو Qt داخل مجلد ngine/.
   * المحرك عبارة عن مكتبة Python نقية، قابلة للاختبار الفردي عبر pytest أو الاستدعاء من سطر الأوامر (CLI).
2. **عزل خيط المعالجة (Non-Blocking UI Invariant):**
   * يُمنع تشغيل أي عملية ذكاء اصطناعي أو قراءة ملفات ضخمة داخل الـ Main UI Thread.
   * كافة العمليات الحسابية تُنفذ داخل HumanizerWorker(QThread) مع بث الإشارات عبر نظام Qt Signals & Slots.
3. **النسخ المؤقت الآمن للمستندات (Shadow Copying):**
   * لا يعمل التطبيق على ملف المستخدم الأصلي مباشرة. يتم إنشاء نسخة عمل مؤقتة في %TEMP%\Humanizer\temp_XXXX.docx لمنع التعليق عند فتح الملف في Microsoft Word.

---

## 3. تسلسل الإقلاع السريع (Boot Sequence)

`mermaid
sequenceDiagram
    autonumber
    participant Main as app/main.py
    participant Platform as platform/licensing.py
    participant Shell as app/shell.py (PySide6)
    participant Updater as platform/updater.py

    Main->>Platform: 1. فحص ملف الترخيص المحلي (Offline Verification)
    Platform-->>Main: 2. حالة الترخيص (ACTIVE / GRACE / EXPIRED / UNLICENSED)
    Main->>Shell: 3. إظهار النافذة الرئيسية فوراً (Instant Launch)
    
    par مهام الخلفية الصامتة (بعد ظهور النافذة بـ 15 ثانية)
        Shell-)Platform: 4. محاولة تجديد صامت للترخيص إن توفر الإنترنت
        Shell-)Updater: 5. فحص التحديثات الصامتة في الخلفية
    end
`

---

## 4. خط تجميع Nuitka للملفات التنفيذية (Build Pipeline)

يتم تجميع التطبيق باستخدام **Nuitka C-Compiler** في وضع --standalone لإنتاج ملف تنفيذي أصيل فائق السرعة والأمان:

`powershell
python -m nuitka 
    --standalone 
    --windows-disable-console 
    --enable-plugin=pyside6 
    --include-package=texthumanize 
    --include-package-data=engine 
    --windows-icon-from-ico=app/styles/icons/app_icon.ico 
    --company-name="Humanizer" 
    --product-name="Humanizer Desktop" 
    --file-version="1.0.0.0" 
    --product-version="1.0.0.0" 
    --output-dir=dist 
    app/main.py
`

### مزايا هذا التكوين:
* ترجمة كود بايثون البرمجي إلى C++ أصيل، مما يحمي الملكية الفكرية من أدوات فك الحزم.
* تجنب خيار --onefile الذي يفك ضغط الملفات في كل تشغيل ويسبب بطئاً وإنذارات كاذبة من مضادات الفيروسات.
* الحفاظ على هيكل مجلد موحد ونظيف يُسلّم مباشرة لـ Inno Setup.

---

## 5. مواصفات مثبت Inno Setup (installer.iss)

* **اسم الملف المخرج:** Humanizer_Setup_v1.0.0.exe.
* **مسار التثبيت الافتراضي:** {localappdata}\Programs\Humanizer (Per-user).
* **إعدادات التحديث التلقائي:**
  * CloseApplications=yes لإغلاق الإصدار القديم تلقائياً قبل فك حزم الملفات الجديدة.
  * دعم التثبيت الصامت عبر المعاملات: /SILENT /NORESTART.
* **التكامل مع النظام:** إنشاء اختصارات في قائمة ابدأ وسطح المكتب، وتسجيل البرنامج في لوحة التحكم (Add/Remove Programs) مع أيقونة رسمية وخيار إلغاء تثبيت نظيف.
