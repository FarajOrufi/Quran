import { createContext, useContext, useEffect, useState } from "react";
const MotionContext = createContext(null);
export function MotionProvider({ children }) {
  const [system, setSystem] = useState(
    matchMedia("(prefers-reduced-motion: reduce)").matches,
  );
  const [manual, setManual] = useState(null);
  const reduced = manual ?? system;
  useEffect(() => {
    const mq = matchMedia("(prefers-reduced-motion: reduce)");
    const changed = () => setSystem(mq.matches);
    mq.addEventListener("change", changed);
    return () => mq.removeEventListener("change", changed);
  }, []);
  useEffect(() => {
    document.documentElement.dataset.reducedMotion = String(reduced);
    return () => delete document.documentElement.dataset.reducedMotion;
  }, [reduced]);
  return (
    <MotionContext.Provider
      value={{ reduced, toggle: () => setManual(!reduced) }}
    >
      {children}
    </MotionContext.Provider>
  );
}
export const useMotionPreference = () => useContext(MotionContext);
export function MotionToggle() {
  const { reduced, toggle } = useMotionPreference();
  return (
    <button className="motion-toggle" aria-pressed={reduced} onClick={toggle}>
      {reduced ? "تشغيل الحركة التلقائية" : "تقليل الحركة"}
    </button>
  );
}
