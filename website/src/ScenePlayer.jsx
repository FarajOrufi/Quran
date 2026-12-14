import { useEffect, useRef, useState } from "react";
import {
  ArrowLeft,
  CaretLeft,
  CaretRight,
  Pause,
  Play,
} from "@phosphor-icons/react";
import { SymbolArt } from "./SymbolArt.jsx";
import { useMotionPreference } from "./MotionPreference.jsx";

export const FADE_MS = 550;
function useSceneVisibility(ref) {
  const [visible, setVisible] = useState(false);
  const [foreground, setForeground] = useState(!document.hidden);
  useEffect(() => {
    const node = ref.current;
    const io = new IntersectionObserver(
      (entries) => setVisible(entries[0].isIntersecting),
      { threshold: 0.08 },
    );
    io.observe(node);
    const change = () => setForeground(!document.hidden);
    document.addEventListener("visibilitychange", change);
    return () => {
      io.disconnect();
      document.removeEventListener("visibilitychange", change);
    };
  }, [ref]);
  return { visible, foreground };
}

function SceneCanvas({ sign, mounted, playing, reduced }) {
  const canvas = useRef(null),
    controller = useRef(null);
  const elapsed = useRef(0);
  const [failed, setFailed] = useState(false);
  const playback = useRef({ playing, reduced });
  playback.current = { playing, reduced };
  useEffect(() => {
    if (!mounted || failed) return;
    let disposed = false;
    const renderer =
      sign.scene === "camel"
        ? import("./scenes/camelWalk.js")
        : import("./scenes/illustrations.js");
    renderer
      .then(({ createScene }) => {
        if (disposed || !canvas.current) return;
        const instance = createScene(
          canvas.current,
          sign,
          () => {
            if (!disposed) setFailed(true);
          },
          elapsed.current,
        );
        controller.current = instance;
        instance?.setPlaying(
          playback.current.playing,
          playback.current.reduced,
        );
      })
      .catch(() => {
        if (!disposed) setFailed(true);
      });
    return () => {
      disposed = true;
      if (controller.current) {
        elapsed.current = controller.current.getElapsed();
        controller.current.dispose();
      }
      controller.current = null;
    };
  }, [sign, mounted, failed]);
  useEffect(
    () => controller.current?.setPlaying(playing, reduced),
    [playing, reduced],
  );
  return (
    <span
      className="scene-art"
      data-renderer={
        failed
          ? "fallback"
          : sign.scene === "camel"
            ? "camel-walk"
            : "illustrated"
      }
    >
      {mounted && !failed ? (
        <canvas ref={canvas} aria-hidden="true" />
      ) : (
        <span className="scene-poster">
          <SymbolArt sign={sign} />
        </span>
      )}
      {failed && <span className="render-note">عرض ثابت</span>}
    </span>
  );
}

export function ScenePlayer({ person, blocked, onEvidence }) {
  const ref = useRef(null);
  const { visible, foreground } = useSceneVisibility(ref);
  const { reduced } = useMotionPreference();
  const [index, setIndex] = useState(0),
    [paused, setPaused] = useState(false),
    [focused, setFocused] = useState(false),
    [hovered, setHovered] = useState(false),
    [explicitPlay, setExplicitPlay] = useState(false);
  const [phase, setPhase] = useState("show");
  const elapsed = useRef(0);
  const signs = person.signs,
    sign = signs[index];
  const playing =
    visible &&
    foreground &&
    !blocked &&
    !paused &&
    (explicitPlay || (!focused && !hovered)) &&
    !reduced;
  useEffect(() => {
    if (!playing) return;
    let frame,
      last = 0;
    const tick = (now) => {
      if (last) elapsed.current += Math.min(now - last, 100);
      last = now;
      const limit = phase === "show" ? sign.durationSeconds * 1000 : FADE_MS;
      if (elapsed.current >= limit) {
        elapsed.current = 0;
        if (phase === "show" && signs.length > 1) setPhase("fade-out");
        else if (phase === "fade-out") {
          setIndex((i) => (i + 1) % signs.length);
          setPhase("fade-in");
        } else setPhase("show");
        if (signs.length > 1) return;
      }
      frame = requestAnimationFrame(tick);
    };
    frame = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(frame);
  }, [playing, phase, index, sign, signs.length]);
  function select(delta) {
    setExplicitPlay(false);
    elapsed.current = 0;
    setPhase("show");
    setIndex((i) => (i + delta + signs.length) % signs.length);
  }
  function holdTransition() {
    // A reader entering during a fade must get a legible event, not a frozen
    // transparent button. Keep its identity and reveal that event immediately.
    if (phase !== "show") {
      elapsed.current = 0;
      setPhase("show");
    }
  }
  return (
    <div
      ref={ref}
      className="scene-player reveal-item"
      data-person={person.id}
      data-event-id={sign.id}
      data-scene={sign.scene}
      data-duration={sign.durationSeconds}
      data-playing={playing}
      data-phase={phase}
      onFocusCapture={() => {
        setFocused(true);
        if (!explicitPlay) holdTransition();
      }}
      onBlurCapture={(e) => {
        if (!e.currentTarget.contains(e.relatedTarget)) setFocused(false);
      }}
      onPointerEnter={(e) => {
        if (e.pointerType === "mouse") {
          setHovered(true);
          if (!explicitPlay) holdTransition();
        }
      }}
      onPointerLeave={() => setHovered(false)}
    >
      <button
        className={`scene-evidence phase-${reduced ? "show" : phase}`}
        onClick={() => onEvidence(sign)}
        aria-label={`${sign.title} — افتح الدليل`}
        style={{ "--scene-duration": `${sign.durationSeconds}s` }}
      >
        <span className="scene-disc">
          <SceneCanvas
            key={sign.id}
            sign={sign}
            mounted={visible}
            playing={playing}
            reduced={reduced}
          />
        </span>
        <span className="symbol-label">{sign.title}</span>
        <span className="symbol-kind">{sign.kind}</span>
        <span className="symbol-action">
          المشهد ودليله <ArrowLeft size={14} />
        </span>
      </button>
      <div className="scene-controls" aria-label={`مشاهد ${person.name}`}>
        <button
          aria-label={`المشهد السابق — ${person.name}`}
          disabled={signs.length < 2}
          onClick={() => select(-1)}
        >
          <CaretRight size={16} />
        </button>
        <span className="scene-counter" dir="ltr">
          {index + 1} / {signs.length}
        </span>
        <button
          aria-label={`المشهد التالي — ${person.name}`}
          disabled={signs.length < 2}
          onClick={() => select(1)}
        >
          <CaretLeft size={16} />
        </button>
        {!reduced && (
          <button
            aria-label={`${paused ? "تشغيل" : "إيقاف"} مشاهد ${person.name}`}
            aria-pressed={paused}
            onClick={() => {
              setExplicitPlay(paused);
              setPaused((p) => !p);
            }}
          >
            {paused ? <Play size={16} /> : <Pause size={16} />}
          </button>
        )}
      </div>
      <span className="scene-duration">
        {reduced
          ? "تنقل يدوي · حركة مخففة"
          : `${sign.durationSeconds} ثوانٍ · ${paused ? "متوقف" : "عرض تلقائي"}`}
      </span>
    </div>
  );
}
