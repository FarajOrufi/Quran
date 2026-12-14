// Bounded read-only QA counters, published infrequently to the canvas dataset.
// Draw time measures JS/Canvas submission, not complete GPU or screen latency.
export function renderMetrics(canvas) {
  let count = 0,
    total = 0,
    max = 0,
    previous = 0,
    gaps = 0,
    gapTotal = 0;
  return {
    frame(now) {
      if (previous) {
        gapTotal += now - previous;
        gaps++;
      }
      previous = now;
    },
    resetFrameClock() {
      previous = 0;
    },
    drawn(start) {
      const elapsed = performance.now() - start;
      count++;
      total += elapsed;
      max = Math.max(max, elapsed);
      if (count === 1 || count % 30 === 0) {
        canvas.dataset.renderedFrames = String(count);
        canvas.dataset.averageDrawMs = (total / count).toFixed(2);
        canvas.dataset.maxDrawMs = max.toFixed(2);
        canvas.dataset.averageFrameMs = gaps
          ? (gapTotal / gaps).toFixed(2)
          : "0";
      }
    },
  };
}
