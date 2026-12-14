import { useEffect, useState } from "react";
import { ArrowLeft, BookOpen, GitBranch, Seal } from "@phosphor-icons/react";
import journey from "./content/journey.json";
import { Modal, Verse } from "./App.jsx";

const honor = (p) =>
  p.id === "muhammad" ? "صلى الله عليه وسلم" : "عليه السلام";
const connected = new Set([
  "ibrahim",
  "ismail",
  "ishaq",
  "yaqub",
  "yusuf",
  "musa",
  "harun",
  "dawud",
  "sulayman",
  "zakariya",
  "yahya",
  "isa",
]);
export function TreePage() {
  const [mode, setMode] = useState("kinship"),
    [detail, setDetail] = useState(null);
  const people = journey.profiles,
    relations = journey.tree.relations;
  const byId = Object.fromEntries(people.map((p) => [p.id, p]));
  useEffect(() => {
    document.title = "شجرة الأنبياء في الإسلام — Quranvs";
  }, []);
  useEffect(() => {
    const id = location.hash.slice(1);
    if (byId[id]) {
      setMode("chronology");
      setDetail({ person: byId[id] });
    }
  }, []);
  function node(id) {
    const person = byId[id];
    return person ? (
      <button className="tree-name" onClick={() => setDetail({ person })}>
        <strong>{person.name}</strong>
        <span>{honor(person)}</span>
      </button>
    ) : (
      <span className="tree-name context-name">
        <strong>{journey.tree.labels[id]}</strong>
        <span>صلة أسرية في القصة</span>
      </span>
    );
  }
  function edge(from, to) {
    const r = relations.find((r) => r.from === from && r.to === to);
    if (!r) return null;
    const label =
      r.islamicSupplement?.label ||
      {
        parenthood_from_birth_context: "بنوة بسياق البشارة",
        father_of_identified_by_narrative: "أبوة صريحة في القصة",
        brother_of: "أخوّة",
        birth_announcement_succession: "بشارة يعقوب من وراء إسحاق",
        gift_and_inheritance: "هبة ووراثة في النص",
        father_of: "أبوة",
        mother_of: "أمومة",
      }[r.type] ||
      r.label;
    return (
      <button
        className={`tree-edge ${r.grade === "ق4" && !r.islamicSupplement ? "context-edge" : ""}`}
        onClick={() => setDetail({ relation: r })}
        aria-label={`${journey.tree.labels[from]} و${journey.tree.labels[to]} — دليل العلاقة`}
      >
        <span>{label}</span>
        <BookOpen size={14} />
      </button>
    );
  }
  const current = detail?.person,
    relation = detail?.relation;
  return (
    <>
      <a className="skip-link" href="#tree-content">
        انتقل إلى الشجرة
      </a>
      <header className="site-header">
        <a className="wordmark" href="/">
          رحلة الأنبياء
        </a>
        <div className="header-flourish" aria-hidden="true">
          <span />
          <Seal size={28} weight="thin" />
          <span />
        </div>
        <nav aria-label="القائمة الرئيسية">
          <a className="nav-link" href="/">
            الرحلة
          </a>
          <a className="nav-link" href="/tree" aria-current="page">
            شجرة الأنبياء
          </a>
        </nav>
      </header>
      <main id="tree-content" className="tree-page">
        <div className="tree-intro">
          <span className="tradition-tag">في ضوء القرآن والسنة</span>
          <h1>شجرة الأنبياء</h1>
          <p>أسماءٌ تجمعها النبوة، وصلاتٌ يبيّنها الدليل.</p>
          <p className="tree-lead">
            نرسم روابط الأسرة التي تثبتها الأدلة الإسلامية، ونفصلها عن التعاقب
            الزمني. لا توجد شجرة متصلة أو قائمة زمنية كاملة ثبت الإجماع على كل
            مواضعها.
          </p>
        </div>
        <div className="tree-modes" aria-label="طريقة عرض العلاقات">
          <button
            aria-pressed={mode === "kinship"}
            onClick={() => setMode("kinship")}
          >
            <GitBranch size={20} />
            روابط النسب والأسرة
          </button>
          <button
            aria-pressed={mode === "chronology"}
            onClick={() => setMode("chronology")}
          >
            <BookOpen size={20} />
            التعاقب وحدود الاتفاق
          </button>
        </div>
        {mode === "kinship" ? (
          <>
            <div className="tree-key">
              <span>
                <i />
                صلة قرابة بنص أو سياق ولادة
              </span>
              <span>
                <i className="dashed" />
                دلالة سياقية؛ لا نجعلها أبوة صريحة
              </span>
              <span>اضغط اسمًا أو رابطًا لقراءة الدليل</span>
            </div>
            <div className="forest">
              <section
                className="family family-ibrahim"
                aria-label="أسرة إبراهيم"
              >
                <h2>من أسرة إبراهيم</h2>
                <div className="branch-root">{node("ibrahim")}</div>
                <div className="two-branches">
                  <div className="branch">
                    {edge("ibrahim", "ismail")}
                    {node("ismail")}
                  </div>
                  <div className="branch">
                    {edge("ibrahim", "ishaq")}
                    {node("ishaq")}
                    {edge("ishaq", "yaqub")}
                    {node("yaqub")}
                    {edge("yaqub", "yusuf")}
                    {node("yusuf")}
                  </div>
                </div>
                <p className="family-note">
                  تجمع الشجرة روابط مختارة؛ لا توصل الأسماء بوسائط لم تثبتها هذه
                  الدراسة. تثبت بنوة يعقوب لإسحاق في السنة الصحيحة، مع أدلة
                  البشارة القرآنية. افتح رابط كل علاقة لقراءة مصدرها.
                </p>
              </section>
              <div className="family-column">
                <section className="family" aria-label="داود وسليمان">
                  <h2>داود وسليمان</h2>
                  {node("dawud")}
                  {edge("dawud", "sulayman")}
                  {node("sulayman")}
                </section>
                <section className="family" aria-label="زكريا ويحيى">
                  <h2>زكريا ويحيى</h2>
                  {node("zakariya")}
                  {edge("zakariya", "yahya")}
                  {node("yahya")}
                </section>
              </div>
              <div className="family-column">
                <section className="family" aria-label="موسى وهارون">
                  <h2>أخوان في النبوة</h2>
                  <div className="sibling-pair">
                    {node("musa")}
                    {edge("musa", "harun")}
                    {node("harun")}
                  </div>
                </section>
                <section className="family" aria-label="أسرة مريم">
                  <h2>عيسى ابن مريم</h2>
                  {node("imran")}
                  {edge("imran", "maryam")}
                  {node("maryam")}
                  {edge("maryam", "isa")}
                  {node("isa")}
                  <p className="family-note">
                    عمران ومريم عقدتان لبيان الصلة الأسرية، وليستا إضافتين إلى
                    قائمة الأنبياء هنا. عيسى عليه السلام ولد من غير أب.
                  </p>
                </section>
              </div>
            </div>
            <section className="unlinked">
              <h2>أسماء لا نصل بينها بخط نسب غير موثق</h2>
              <p>
                تظهر مستقلة في هذا الرسم؛ غياب الرابط لا يعني نفي القرابة. ومنهم
                من ثبتت معاصرته لغيره دون نص نسب في هذه الدراسة.
              </p>
              <div className="unlinked-grid">
                {people
                  .filter((p) => !connected.has(p.id))
                  .map((p) => (
                    <div key={p.id}>
                      {node(p.id)}
                      {p.qualification && <small>{p.qualification}</small>}
                    </div>
                  ))}
              </div>
            </section>
          </>
        ) : (
          <section className="chronology-section">
            <div className="chronology-explanation">
              <h2>ما يثبته الدليل، وما يبقى غير محسوم</h2>
              <p>
                هذا اختيار عرض من بحث إسلامي. «ثابت بالنص» تصف العلاقة المذكورة
                في البطاقة، ولا تعني أن موضعها بين جميع الأسماء أو سنوات حياتها
                قطعي. لا نرتب الأنبياء بحسب الفضل.
              </p>
            </div>
            <div className="chronology-grid">
              {people.map((p) => (
                <button
                  className="chronology-card"
                  id={p.id}
                  key={p.id}
                  onClick={() => setDetail({ person: p })}
                >
                  <span
                    className={`certainty ${p.chronology.status === "ثابت بالنص" ? "established" : "qualified"}`}
                  >
                    {p.chronology.status === "ثابت بالنص"
                      ? "علاقة ثابتة بالنص"
                      : p.chronology.status}
                  </span>
                  <h3>
                    {p.name}
                    <small>{honor(p)}</small>
                  </h3>
                  <p>{p.chronology.relation}</p>
                  <span className="card-evidence">
                    اقرأ الدليل وحدوده <ArrowLeft size={16} />
                  </span>
                </button>
              ))}
            </div>
          </section>
        )}
        <footer className="tree-footer">
          <p>
            المصادر الإسلامية وحدها مرجع هذه الصفحة. النقل الحرفي للآيات مفصول
            عن الاستنتاج التاريخي ومراجعة العلماء.
          </p>
          <a href="/">
            العودة إلى الرحلة <ArrowLeft size={16} />
          </a>
        </footer>
      </main>
      <Modal
        open={!!detail}
        onClose={() => setDetail(null)}
        contentKey={current?.id || relation?.id}
        title={relation ? "العلاقة ودليلها" : `في آيات ${current?.name || ""}`}
        className="tree-evidence"
      >
        {relation ? (
          <div className="detail-content">
            <div className="detail-person">
              {journey.tree.labels[relation.from]} <ArrowLeft size={21} />{" "}
              {journey.tree.labels[relation.to]}
            </div>
            <h3>{relation.islamicSupplement?.label || relation.label}</h3>
            <p className="context-note">
              {journey.tree.gradeDefinitions[relation.grade]}
            </p>
            <p>
              {relation.displayDirectParent
                ? "رابط جيل مباشر وفق تصنيف الدراسة."
                : "لا يستخدم هذا الرابط سهم أبوة مباشرة في هذا الرسم."}
            </p>
            {relation.islamicSupplement && (
              <div className="context-note">
                <p>{relation.islamicSupplement.description}</p>
                <a
                  href={relation.islamicSupplement.url}
                  target="_blank"
                  rel="noreferrer"
                >
                  {relation.islamicSupplement.title}
                </a>
              </div>
            )}
            <div className="evidence-list">
              {relation.verses.map((v) => (
                <Verse key={v.reference} verse={v} />
              ))}
            </div>
          </div>
        ) : (
          current && (
            <div className="detail-content">
              <div className="detail-person">
                {current.name}
                <span>{honor(current)}</span>
              </div>
              {current.qualification && (
                <p className="context-note">{current.qualification}</p>
              )}
              <h3>
                {current.chronology.status === "ثابت بالنص"
                  ? "العلاقة الثابتة بالنص"
                  : current.chronology.status}
              </h3>
              <p>{current.chronology.relation}</p>
              <p className="context-note">{current.chronology.limits}</p>
              <div className="evidence-list">
                {current.chronology.verses.map((v) => (
                  <Verse key={v.reference} verse={v} />
                ))}
              </div>
              {current.chronology.hadiths.map((h) => (
                <figure className="hadith-quote" key={h.id}>
                  <blockquote>{h.text}</blockquote>
                  <figcaption>
                    {h.source_note}
                    <br />
                    <a href={h.url} target="_blank" rel="noreferrer">
                      مصدر الحديث
                    </a>
                  </figcaption>
                </figure>
              ))}
              <p className="visual-note">
                مصدر دراسة التسلسل: بحث وكيل الحديث داخل المشروع، مع نقل مواضع
                الخلاف عن المصادر الإسلامية، لا دعوى إجماع لجميع الصفوف.
              </p>
              <a
                href={current.chronology.sourceUrl}
                target="_blank"
                rel="noreferrer"
              >
                مرجع جمع التسلسل ونقوله
              </a>
              <br />
              <a className="text-button" href={`/#${current.id}`}>
                انتقل إلى محطة {current.name}
                <ArrowLeft size={16} />
              </a>
            </div>
          )
        )}
        <p className="source-credit">
          الآيات من XML المحفوظ ·{" "}
          <a href="https://tanzil.net" target="_blank" rel="noreferrer">
            مشروع تنزيل
          </a>{" "}
          · <a href="/TANZIL-LICENSE.txt">إشعار حقوق النص</a>
        </p>
      </Modal>
    </>
  );
}
