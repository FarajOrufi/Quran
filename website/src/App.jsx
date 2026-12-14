import { useEffect, useRef, useState } from "react";
import {
  ArrowDown,
  ArrowUp,
  ArrowLeft,
  BookOpen,
  CaretDown,
  Check,
  Seal as EightPointedStar,
  X,
} from "@phosphor-icons/react";
import journey from "./content/journey.json";
import { IconLoader2 } from "@tabler/icons-react";
import { NameLockup } from "./NameLockup.jsx";
import { ScenePlayer } from "./ScenePlayer.jsx";
import { SymbolArt } from "./SymbolArt.jsx";
import { MotionToggle } from "./MotionPreference.jsx";
import "@fontsource/amiri/400.css";
import "@fontsource/amiri/700.css";
import "@fontsource/noto-naskh-arabic/400.css";
import "@fontsource/noto-naskh-arabic/600.css";

const honor = (p) => (p.name === "محمد" ? "صلى الله عليه وسلم" : "عليه السلام");

export function Verse({ verse }) {
  return (
    <figure className="verse">
      <blockquote lang="ar">{verse.text}</blockquote>
      <figcaption>
        سورة {verse.suraName} · الآية {verse.aya}
        <span className="verse-ref" dir="ltr">
          {verse.reference}
        </span>
      </figcaption>
    </figure>
  );
}
export function Modal({
  open,
  onClose,
  title,
  children,
  className = "",
  contentKey,
}) {
  const ref = useRef(null);
  useEffect(() => {
    const node = ref.current;
    if (open && !node.open) {
      node.showModal();
      document.body.classList.add("modal-open");
    }
    if (!open && node.open) node.close();
    return () => document.body.classList.remove("modal-open");
  }, [open]);
  useEffect(() => {
    if (open) ref.current.scrollTop = 0;
  }, [open, contentKey]);
  return (
    <dialog
      ref={ref}
      className={`sheet ${className}`}
      aria-labelledby={`${className || "detail"}-title`}
      onCancel={onClose}
      onClose={onClose}
      onClick={(e) => {
        if (e.target === ref.current) onClose();
      }}
    >
      <div className="sheet-inner" onClick={(e) => e.stopPropagation()}>
        <div className="sheet-heading">
          <h2 id={`${className || "detail"}-title`}>{title}</h2>
          <span className="heading-line" />
          <button
            className="icon-button"
            aria-label="إغلاق"
            onClick={onClose}
            autoFocus
          >
            <X size={28} weight="light" />
          </button>
        </div>
        {children}
      </div>
    </dialog>
  );
}
export function App() {
  const people = journey.profiles;
  const [activeId, setActiveId] = useState(people[0].id);
  const [detail, setDetail] = useState(null);
  const [indexOpen, setIndexOpen] = useState(false);
  const [query, setQuery] = useState("");
  const [methodOpen, setMethodOpen] = useState(false);
  const activeIndex = people.findIndex((p) => p.id === activeId);
  const active = people[activeIndex] || people[0];
  const currentPerson = detail && people.find((p) => p.id === detail.personId);
  const currentSign = currentPerson?.signs.find((s) => s.id === detail?.signId);
  const goTo = (id) => {
    const fromIndex = indexOpen;
    if (fromIndex) {
      // Finish native dialog focus restoration before moving the background page.
      document.querySelector(".index-sheet")?.close();
      document.body.classList.remove("modal-open");
    }
    setIndexOpen(false);
    requestAnimationFrame(() => {
      const target = document.getElementById(id);
      if (!target) return;
      target.scrollIntoView({
        behavior:
          fromIndex || matchMedia("(prefers-reduced-motion: reduce)").matches
            ? "instant"
            : "smooth",
        block: "start",
      });
      history.replaceState(null, "", `#${id}`);
      target.querySelector("h2")?.focus({ preventScroll: true });
    });
  };
  useEffect(() => {
    const stations = [...document.querySelectorAll(".station")];
    if (!("IntersectionObserver" in window)) {
      stations.forEach((n) => n.classList.add("revealed"));
      return;
    }
    const reveal = new IntersectionObserver(
      (entries) =>
        entries.forEach((e) => {
          if (e.isIntersecting) {
            e.target.classList.add("revealed");
            reveal.unobserve(e.target);
          }
        }),
      { threshold: 0.13 },
    );
    const current = new IntersectionObserver(
      (entries) =>
        entries.forEach((e) => {
          if (e.isIntersecting) setActiveId(e.target.id);
        }),
      { rootMargin: "-28% 0px -48% 0px", threshold: 0 },
    );
    stations.forEach((n) => {
      reveal.observe(n);
      current.observe(n);
    });
    document.documentElement.dataset.motion = "ready";
    let hash = "";
    try {
      hash = decodeURIComponent(location.hash.slice(1));
    } catch {
      /* Ignore an invalid fragment. */
    }
    if (people.some((p) => p.id === hash))
      requestAnimationFrame(() =>
        document.getElementById(hash)?.scrollIntoView({ block: "start" }),
      );
    return () => {
      reveal.disconnect();
      current.disconnect();
      delete document.documentElement.dataset.motion;
    };
  }, [people]);
  const openDetail = (person, sign) =>
    setDetail({ personId: person.id, signId: sign?.id });
  const normalizeSearch = (s) =>
    s.replace(/[أإآ]/g, "ا").replace(/[\u064B-\u065F]/g, "");
  const filtered = people.filter((p) =>
    normalizeSearch(p.name).includes(normalizeSearch(query.trim())),
  );
  return (
    <>
      <a className="skip-link" href="#journey">
        انتقل إلى الرحلة
      </a>
      <header className="site-header">
        <a className="wordmark" href="#" aria-label="رحلة الأنبياء — البداية">
          رحلة الأنبياء
        </a>
        <div className="header-flourish" aria-hidden="true">
          <span />
          <EightPointedStar size={28} weight="thin" />
          <span />
        </div>
        <nav aria-label="القائمة الرئيسية">
          <a className="nav-link" href="/" aria-current="page">
            الرحلة
          </a>
          <a className="nav-link" href="/tree">
            شجرة الأنبياء
          </a>
          <button
            className="nav-link index-trigger"
            onClick={() => {
              setQuery("");
              setIndexOpen(true);
            }}
          >
            اختر نبيًا
            <CaretDown size={16} weight="light" />
          </button>
        </nav>
      </header>
      <main id="journey">
        <div className="journey-intro">
          <span className="tradition-tag">في ضوء القرآن والسنة</span>
          <br />
          <span className="eyebrow">رحلة في الآيات</span>
          <p>من آدم عليه السلام إلى محمد ﷺ</p>
          <MotionToggle />
          <a
            href={`#${people[0].id}`}
            className="intro-down"
            aria-label="ابدأ الرحلة"
          >
            <ArrowDown size={21} weight="light" />
          </a>
        </div>
        <aside className="progress-rail" aria-label="التنقل بين المحطات">
          <button
            onClick={() => goTo(people[Math.max(activeIndex - 1, 0)].id)}
            disabled={activeIndex === 0}
            className="rail-node previous"
            aria-label="المحطة السابقة"
          >
            <span />
          </button>
          <span className="rail-track" />
          <button
            className="rail-node current"
            onClick={() => setIndexOpen(true)}
            aria-label={`المحطة الحالية: ${active.name}. افتح الفهرس`}
          >
            <span />
          </button>
          <span className="rail-track bottom" />
          <button
            onClick={() =>
              goTo(people[Math.min(activeIndex + 1, people.length - 1)].id)
            }
            disabled={activeIndex === people.length - 1}
            className="rail-node next"
            aria-label="المحطة التالية"
          >
            <span />
          </button>
          <span className="rail-label">{active.name}</span>
        </aside>
        {people.map((p, i) => (
          <section
            className={`station ${p.symbolSign ? "has-symbol" : "name-only"}`}
            id={p.id}
            key={p.id}
            onFocusCapture={(e) => e.currentTarget.classList.add("revealed")}
            aria-labelledby={`${p.id}-name`}
          >
            <span className="station-overline reveal-item">
              {i === 0
                ? "بداية الرحلة"
                : i === people.length - 1
                  ? "ختام الرحلة"
                  : "من محطات الرحلة"}
            </span>
            <div className="name-stage">
              <IconLoader2
                className="name-orbit reveal-item"
                stroke={0.055}
                aria-hidden="true"
              />
              <NameLockup person={p} />
              {!!p.signs.length && (
                <ScenePlayer
                  person={p}
                  blocked={!!detail || indexOpen || methodOpen}
                  onEvidence={(s) => openDetail(p, s)}
                />
              )}
            </div>
            <div className="station-copy reveal-item">
              <p>{p.summary}</p>
              {p.qualification && (
                <p className="qualification">{p.qualification}</p>
              )}
              <button className="text-button" onClick={() => openDetail(p)}>
                <BookOpen size={18} weight="light" />
                تأمّل الآيات
                <ArrowLeft size={16} weight="light" />
              </button>
              <details className="order-note">
                <summary>
                  {p.chronology.status === "ثابت بالنص"
                    ? "علاقته بمن قبله وبعده"
                    : `موضعه الزمني: ${p.chronology.status}`}
                </summary>
                <p>{p.chronology.relation}</p>
                <p>{p.chronology.limits}</p>
                <a href={`/tree#${p.id}`}>الأدلة في صفحة الشجرة</a>
              </details>
            </div>
            {i < people.length - 1 && (
              <button
                className="next-station"
                onClick={() => goTo(people[i + 1].id)}
                aria-label={`تابع إلى ${people[i + 1].name}`}
              >
                <span className="connector" />
                <ArrowDown size={17} weight="light" />
                <span className="next-name">{people[i + 1].name}</span>
              </button>
            )}
          </section>
        ))}
        <footer className="site-footer">
          <EightPointedStar size={27} weight="thin" aria-hidden="true" />
          <p>رحلة للتعرّف والتأمّل في الآيات</p>
          <p className="footer-note">
            مصادر الرحلة إسلامية. مواضع الخلاف ظاهرة؛ مسار التصفح لا يمثل نسبًا
            أو تأريخًا قطعيًا لكل اسم.
          </p>
          <div className="footer-links">
            <button className="text-button" onClick={() => setMethodOpen(true)}>
              عن الرحلة ومصادرها
            </button>
            <a href="https://tanzil.net" target="_blank" rel="noreferrer">
              النص القرآني: مشروع تنزيل
            </a>
            <button className="text-button" onClick={() => goTo(people[0].id)}>
              إلى البداية
              <ArrowUp size={16} />
            </button>
          </div>
        </footer>
      </main>
      <Modal
        open={!!detail}
        contentKey={`${detail?.personId}:${detail?.signId || ""}`}
        onClose={() => setDetail(null)}
        title={
          currentSign ? "المشهد ودليله" : `في آيات ${currentPerson?.name || ""}`
        }
      >
        {currentPerson && (
          <div className="detail-content">
            <div className="detail-person">
              {currentPerson.name}
              <span>{honor(currentPerson)}</span>
            </div>
            {currentSign ? (
              <>
                <div className="sign-heading">
                  <span className="detail-icon">
                    <SymbolArt sign={currentSign} size={40} />
                  </span>
                  <div>
                    <span className="eyebrow">{currentSign.kind}</span>
                    <h3>{currentSign.title}</h3>
                  </div>
                </div>
                <p className="detail-description">{currentSign.description}</p>
                <div className="evidence-list">
                  {currentSign.verses.map((v) => (
                    <Verse verse={v} key={v.reference} />
                  ))}
                </div>
                {currentSign.note && (
                  <p className="context-note">{currentSign.note}</p>
                )}
                <p className="visual-note">{currentSign.visualNote}</p>
                {!!currentSign.commentarySources?.length && (
                  <div
                    className="commentary-links"
                    aria-label="مراجع شرح المعنى"
                  >
                    <span>شرح المعنى:</span>
                    {currentSign.commentarySources.map((s, i) => (
                      <a key={i} href={s.url} target="_blank" rel="noreferrer">
                        {{
                          saadi: "السعدي",
                          katheer: "ابن كثير",
                          tabary: "الطبري",
                        }[s.title] || s.title}
                      </a>
                    ))}
                  </div>
                )}
              </>
            ) : (
              <>
                <p className="detail-description">{currentPerson.summary}</p>
                {currentPerson.qualification && (
                  <p className="context-note">{currentPerson.qualification}</p>
                )}
                <div className="evidence-list">
                  {currentPerson.verses.map((v) => (
                    <Verse verse={v} key={v.reference} />
                  ))}
                </div>
                {currentPerson.signs.length > 0 && (
                  <div className="more-signs">
                    <h3>آيات ودلالات من قصته</h3>
                    {currentPerson.signs.map((s) => (
                      <button
                        onClick={() => openDetail(currentPerson, s)}
                        className="sign-link"
                        key={s.id}
                      >
                        <SymbolArt sign={s} size={28} />
                        <span>
                          {s.title}
                          <small>{s.kind}</small>
                        </span>
                        <ArrowLeft size={18} weight="light" />
                      </button>
                    ))}
                  </div>
                )}
              </>
            )}
            {currentSign && (
              <button
                className="text-button all-evidence"
                onClick={() => openDetail(currentPerson)}
              >
                <BookOpen size={18} weight="light" />
                كل آيات هذه المحطة
                <ArrowLeft size={16} weight="light" />
              </button>
            )}
            <button className="return-button" onClick={() => setDetail(null)}>
              العودة إلى الرحلة
            </button>
            <p className="source-credit">
              النص من مشروع تنزيل · نُقل حرفيًا من المصدر المحفوظ
            </p>
          </div>
        )}
      </Modal>
      <Modal
        open={indexOpen}
        onClose={() => setIndexOpen(false)}
        title="اختر نبيًا"
        className="index-sheet"
      >
        <p className="index-caption">انتقل إلى أي محطة في الرحلة</p>
        <label className="search-label" htmlFor="name-search">
          ابحث بالاسم
        </label>
        <input
          type="search"
          id="name-search"
          placeholder="اسم النبي…"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
        />
        <div className="name-index">
          {filtered.map((p) => (
            <button
              key={p.id}
              onClick={() => goTo(p.id)}
              aria-current={p.id === activeId ? "location" : undefined}
            >
              <span>{p.name}</span>
              {p.id === activeId ? (
                <Check size={18} weight="light" />
              ) : (
                <ArrowLeft size={17} weight="light" />
              )}
            </button>
          ))}
        </div>
        {!filtered.length && (
          <p className="empty-state">
            لم نجد اسمًا مطابقًا. جرّب كتابة جزء من الاسم.
          </p>
        )}
      </Modal>
      <Modal
        open={methodOpen}
        onClose={() => setMethodOpen(false)}
        title="عن الرحلة ومصادرها"
        className="method-sheet"
      >
        <div className="method-content">
          <p>
            تعتمد الرحلة والشجرة المصادر الإسلامية وحدها: القرآن الكريم والسنة
            الصحيحة ومراجعات علماء الإسلام. مادة المسيحية منفصلة، ولا تستعمل
            لإثبات ترتيب أو نسب أو معجزة هنا. يبدأ العرض بآدم ويختتم بمحمد صلى
            الله عليه وسلم، وتبيّن حدود العلاقات ومواضع الخلاف؛ ليس ترتيبًا قطعيًا
            لجميع الأسماء.
          </p>
          <p>
            تدل المشاهد على المعجزات أو الأحداث والنعم المذكورة في أدلتها، ويُبيّن
            نوع كل منها. الرسوم المتحركة ذات المظهر المجسّم تصورات رمزية للأشياء،
            وليست توثيقًا لهيئتها التاريخية أو تصويرًا للأنبياء. يستغرق كل مشهد من
            3 إلى 9 ثوانٍ، ويمكن إيقافه أو التنقل يدويًا.
          </p>
          <p>
            النص القرآني بالرسم العثماني، برواية حفص عن عاصم، من مشروع تنزيل،
            الإصدار 1.1. نُقل من XML المحفوظ دون تعديل الحروف أو الحركات أو
            العلامات. سلامة النقل التقنية منفصلة عن المراجعة العلمية
            للاستنتاجات.
          </p>
          <a href="https://tanzil.net" target="_blank" rel="noreferrer">
            مشروع تنزيل
          </a>
          <span> · </span>
          <a href="/TANZIL-LICENSE.txt" target="_blank" rel="noreferrer">
            إشعار حقوق النص
          </a>
          <span> · </span>
          <a
            href="https://tanzil.net/docs/Text_License"
            target="_blank"
            rel="noreferrer"
          >
            شروط استخدام النص
          </a>
        </div>
      </Modal>
    </>
  );
}
