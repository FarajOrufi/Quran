import { useLayoutEffect, useRef } from "react";

// Fit the rendered Arabic glyphs, rather than estimating width from letter count.
// Amiri's tall ascenders and deep descenders need separate optical centering.
export function NameLockup({ person }) {
  const frameRef = useRef(null);
  const headingRef = useRef(null);

  useLayoutEffect(() => {
    const frame = frameRef.current;
    const heading = headingRef.current;
    const ink = heading.querySelector(".name-ink");
    const baseline = heading.querySelector(".name-baseline");
    const context = document.createElement("canvas").getContext("2d");
    if (!context) return;
    let disposed = false;

    const fit = () => {
      if (disposed || !frame.clientWidth || !frame.clientHeight) return;
      context.direction = "rtl";
      context.textAlign = "center";
      context.font = "700 100px Amiri";
      const sample = context.measureText(person.name);
      const inkWidth =
        sample.actualBoundingBoxLeft + sample.actualBoundingBoxRight;
      const inkHeight =
        sample.actualBoundingBoxAscent + sample.actualBoundingBoxDescent;
      const maxWidth = frame.clientWidth - 12;
      const maxHeight = frame.clientHeight * 0.82;
      const stageWidth = frame.closest(".name-stage").clientWidth;
      const maxSize = stageWidth * 0.44;
      const centerOffset =
        frame.parentElement.offsetTop +
        frame.offsetTop +
        frame.clientHeight / 2 -
        stageWidth / 2;
      // The library orbit has radius 9 in a 24-unit viewBox. Keep even the
      // corners of the ink bounding box inside it, with an inner margin.
      const radius = (stageWidth * 9) / 24 - 10;
      const a = (inkWidth ** 2 + inkHeight ** 2) / 4;
      const b = Math.abs(centerOffset) * inkHeight;
      const c = centerOffset ** 2 - radius ** 2;
      const circleSize = (100 * (-b + Math.sqrt(b * b - 4 * a * c))) / (2 * a);
      const size = Math.min(
        maxSize,
        circleSize,
        (100 * maxWidth) / inkWidth,
        (100 * maxHeight) / inkHeight,
      );
      heading.style.fontSize = `${size}px`;
      context.font = `700 ${size}px Amiri`;
      const metrics = context.measureText(person.name);
      const box = heading.getBoundingClientRect();
      const baselineY = baseline.getBoundingClientRect().top - box.top;
      const inkCenterY =
        baselineY +
        (metrics.actualBoundingBoxDescent - metrics.actualBoundingBoxAscent) /
          2;
      const shiftY = box.height / 2 - inkCenterY;
      const shiftX =
        (metrics.actualBoundingBoxLeft - metrics.actualBoundingBoxRight) / 2;
      ink.style.translate = `${shiftX}px ${shiftY}px`;
      heading.dataset.inkWidth = String(
        metrics.actualBoundingBoxLeft + metrics.actualBoundingBoxRight,
      );
      heading.dataset.inkHeight = String(
        metrics.actualBoundingBoxAscent + metrics.actualBoundingBoxDescent,
      );
      heading.dataset.inkShiftY = String(shiftY);
    };

    fit();
    const resize = new ResizeObserver(fit);
    resize.observe(frame);
    document.fonts.ready.then(fit);
    document.fonts.addEventListener("loadingdone", fit);
    return () => {
      disposed = true;
      resize.disconnect();
      document.fonts.removeEventListener("loadingdone", fit);
    };
  }, [person.name]);

  return (
    <div className="name-lockup reveal-item">
      <div className="name-glyph-frame" ref={frameRef}>
        <h2 id={`${person.id}-name`} tabIndex={-1} ref={headingRef}>
          <span className="name-ink">{person.name}</span>
          <span className="name-baseline" aria-hidden="true" />
        </h2>
      </div>
      <p
        className={`honorific ${person.name === "محمد" ? "long-honorific" : ""}`}
      >
        <span className="honorific-text">
          {person.name === "محمد" ? "صلى الله عليه وسلم" : "عليه السلام"}
        </span>
      </p>
    </div>
  );
}
