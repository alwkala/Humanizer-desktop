# مواصفات محرك المعالجة ونواة الـ NLP (Humanizer Core Engine Specification)

**المعرف:** ARCH-DESKTOP-02-ENGINE-SPEC · **التاريخ:** 2026-10-11 · **الحالة:** Approved · **الإصدار:** 1.0.0

> **الفكرة المحورية:** يوثق هذا الملف المواصفات الدقيقة لمحرك الذكاء الاصطناعي ومعالجة النصوص (Humanizer Core)، وخوارزميات نحت الـ Perplexity، وحماية الاستشهادات الأكاديمية بدقة 100%، وحساب مقاييس التباين الإيقاعي وكواشف الـ AI دون أي اعتماد على واجهة المستخدم.

---

## 1. مخطط تدفق معالجة المستندات (Processing Pipeline)

`mermaid
graph TD
    InputDoc[مستند Word الأصلي .docx / نص خام] --> ShadowCopy[إنشاء نسخة مؤقتة آمنة Shadow Copy]
    ShadowCopy --> CitationMask[عزل الاستشهادات الأكاديمية والقوانين CitationMasker]
    
    subgraph "Core NLP Transformation (Paragraph by Paragraph)"
        CitationMask --> TokenizedText[نصوص معزولة الرموز]
        TokenizedText --> PerplexitySculpt[نحت تباين الحيرة الإحصائية Perplexity Sculptor]
        PerplexitySculpt --> AdversarialOpt[التحسين التكيفي المقاوم PHANTOM™ Optimization]
        AdversarialOpt --> BurstinessTune[ضبط تباين أطوال الجمل Burstiness >= 0.40]
    end
    
    BurstinessTune --> RestoreCitations[استرجاع الاستشهادات الأصلية بدقة 100%]
    RestoreCitations --> DocxAssemble[إعادة بناء مستند Word مع الحفاظ على التنسيقات]
    DocxAssemble --> QualityAudit[فحص بوابات الجودة TextMetrics & QualityGate]
    QualityAudit --> OutputDoc[المستند النهائي المعتمد بنسبة كشف <= 15%]
`

---

## 2. العقد البرمجي الموحد للمحرك (EngineProtocol)

يجب أن ينفذ المحرك الواجهة القياسية التالية لضمان إمكانية استدعائه بسلاسة من الواجهة أو من سطر الأوامر (CLI):

`python
from typing import Callable, Optional, Dict, Any
from dataclasses import dataclass

@dataclass
class EngineProgress:
    percentage: int           # 0 to 100
    current_step: str         # "masking", "sculpting", "verifying", "assembling"
    paragraphs_done: int
    total_paragraphs: int

@dataclass
class TransformationResult:
    success: bool
    output_path: str
    word_count: int
    burstiness_score: float
    initial_ai_score: float
    final_ai_score: float
    citations_preserved: int
    error_message: Optional[str] = None

class HumanizerEngineProtocol:
    def humanize_text(
        self,
        text: str,
        target_score: float = 0.15,
        profile: str = "academic",
        protect_citations: bool = True
    ) -> str:
        """معالجة نصوص مباشرة مع خفض نسبة كشف الذكاء الاصطناعي."""
        ...

    def humanize_docx(
        self,
        input_docx: str,
        output_docx: str,
        target_score: float = 0.15,
        profile: str = "academic",
        protect_citations: bool = True,
        progress_callback: Optional[Callable[[EngineProgress], None]] = None,
        cancel_token: Optional[Callable[[], bool]] = None
    ) -> TransformationResult:
        """معالجة مستند Word كامل فقرة تلو الأخرى مع دعم إلغاء المهمة وإرسال نسب التقدم."""
        ...

    def analyze_metrics(self, text: str) -> Dict[str, Any]:
        """فحص قياسي فوري لمؤشرات الـ Burstiness و TTR ومصطلحات الـ Slop ودرجة كاشف الـ AI."""
        ...
`

---

## 3. محرك عزل وحماية الاستشهادات (CitationMasker)

* **الهدف:** منع تشويه أسماء الباحثين، سنوات النشر، أرقام الصفحات، والقوانين والتشريعات المحلية أثناء عمليات إعادة الصياغة اللغوية.
* **النمط التعبيري (Regex Patterns):**
  * استشهادات هارفارد و APA: `\([A-Z][a-zA-Z\s]+(?:et\s+al\.)?,\s*\d{4}[a-z]?(?:,\s*p\.\s*\d+)?\)`
  * القوانين واللوائح والتشريعات العامة: `\b(?:(?:Federal|State|Public|Civil|Commercial|Labor)?\s*Law\s+No\.\s*\d+[\d/]*|Decree\s+No\.\s*\d+[\d/]*|Article\s+\d+)\b`
* **آلية الاستبدال:** استبدال كل عنصر برمز مميز محمي لا تتطرق إليه نماذج اللغة (مثل [[__CITATION_TOKEN_001__]]).
* **ضمان الاسترجاع:** التحقق الآلي الصارم من أن عدد الرموز المسترجعة يطابق تماماً عدد الرموز المحمية بنسبة 100%.

---

## 4. محرك كسر النمطية ونحت التباين (Perplexity & Burstiness Sculptor)

* **كسر التناظر الجملي (Sentence Length Variance):**
  * نماذج اللغة التوليدية تنتج جملاً متقاربة في الطول بشكل رتيب.
  * يفرض المحرك توزيعاً إيقاعياً يجمع بين:
    * جمل قصيرة ومباشرة (< 10 كلمات) بنسبة لا تقل عن 20%.
    * جمل مركبة غنية بالأفكار (> 25 كلمة) بنسبة لا تقل عن 15%.
  * تحقيق معامل تباين (Burstiness Score = $\sigma / \mu \ge 0.45$).
* **خوارزمية التحسين التكيفي (Adaptive Humanization):**
  * استدعاء 	exthumanize.humanize_until_human() مع دعم تدرج PHANTOM™ حتى تنخفض احتمالية الـ AI إلى أقل من 15% وتصنيف human.
* **الحظر التام للمصطلحات النمطية (Zero AI Slop Rule):**
  * فحص تلقائي يمنع مصطلحات الذكاء الاصطناعي المبتذلة (مثل: delve, 	apestry, eacon, crucible, pivotal role, 	estament to).

---

## 5. محول التشغيل الخلفي للواجهة (QThread Worker Adapter)

لكي تتواصل واجهة PySide6 مع المحرك دون تعليق النافذة، يتم ربط المحرك عبر محول مخصص في خيط خلفي:

`python
from PySide6.QtCore import QThread, Signal

class HumanizerWorker(QThread):
    progress_changed = Signal(int, str)       # (percentage, status_text)
    finished_success = Signal(object)         # (TransformationResult)
    failed = Signal(str)                      # (error_message)

    def __init__(self, engine, input_path, output_path, target_score, profile):
        super().__init__()
        self.engine = engine
        self.input_path = input_path
        self.output_path = output_path
        self.target_score = target_score
        self.profile = profile
        self._is_cancelled = False

    def cancel(self):
        self._is_cancelled = True

    def run(self):
        try:
            result = self.engine.humanize_docx(
                input_docx=self.input_path,
                output_docx=self.output_path,
                target_score=self.target_score,
                profile=self.profile,
                progress_callback=lambda p: self.progress_changed.emit(p.percentage, p.current_step),
                cancel_token=lambda: self._is_cancelled
            )
            if self._is_cancelled:
                self.failed.emit("تم إلغاء العملية بواسطة المستخدم.")
            else:
                self.finished_success.emit(result)
        except Exception as e:
            self.failed.emit(str(e))
`
