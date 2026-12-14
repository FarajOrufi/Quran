// Atlas coordinates: source bounds, hip, knee and ankle, then stage anchor.
import { renderMetrics } from "./renderMetrics.js";
const legs = [
  [375, 590, 481, 438, 450, 315, 456],
  [914, 1120, 1000, 982, 984, 726, 505],
  [123, 317, 226, 175, 170, 248, 449],
  [650, 854, 742, 721, 714, 650, 505],
];

export function drawCamel(ctx, sheet, time, duration, still) {
  const stride = time / 1.56;
  const phase = stride * Math.PI * 2;
  const travel = still ? 0 : 126 * (Math.min(1, time / duration) - 0.5);
  const bounce = still ? 0 : 9 * Math.cos(2 * phase);
  const roll = still ? 0 : 0.019 * Math.sin(phase - 0.4);
  ctx.scale(0.648, 0.648);
  ctx.translate(-625 + travel, -550);

  function shadow(x, y, width, height, alpha) {
    ctx.save();
    ctx.translate(x, y);
    ctx.scale(width, height);
    const g = ctx.createRadialGradient(0, 0, 0, 0, 0, 1);
    g.addColorStop(0, "rgba(100,58,20," + alpha + ")");
    g.addColorStop(1, "rgba(125,76,25,0)");
    ctx.fillStyle = g;
    ctx.fillRect(-1, -1, 2, 2);
    ctx.restore();
  }
  shadow(495, 1084, 520, 52, 0.24);

  function leg(index) {
    const [left, right, hip, knee, ankle, x, y] = legs[index];
    const front = index % 2 === 1,
      far = index < 2;
    // A lateral walk: each hind foot leads the forefoot on its own side.
    const p = (stride + (far ? 0.5 : 0) + (front ? 0.83 : 1)) % 1;
    const swing = Math.max(0, (p - 0.62) / 0.38);
    const lift = still ? 0 : Math.sin(Math.PI * swing) ** 2;
    const step = still
      ? far
        ? 44
        : -44
      : 105 * (swing ? -Math.cos(Math.PI * swing) : 1 - (2 * p) / 0.62);
    const top = y + bounce + roll * (x - 530);
    const ground = far ? 1062 : 1092;
    const fx = x + step - (front ? 5 : 22);
    const fy = ground - 78 - lift * 75;
    const kx = (x + fx) / 2 + (front ? 1 : -1) * (16 + lift * 72);
    const ky = (top + fy) / 2 + (front ? -12 : 7);
    shadow(fx + 35, ground, 120, 16, 0.38 * (1 - lift));
    // Keep joint cross sections aligned as the knee flexes.
    function bone(sx, sy, ex, ey, ax, ay, bx, by, start, end) {
      ctx.save();
      ctx.translate(ax, ay);
      ctx.transform(
        1,
        0,
        (bx - ax - ex + sx) / (ey - sy),
        (by - ay) / (ey - sy),
        0,
        0,
      );
      ctx.drawImage(
        sheet,
        left,
        start,
        right - left,
        end - start,
        left - sx,
        start - sy,
        right - left,
        end - start,
      );
      ctx.restore();
    }
    bone(ankle, 1150, ankle, 1228, fx, fy, fx + lift * 17, fy + 78, 1146, 1242);
    bone(knee, 956, ankle, 1150, kx, ky, fx, fy, 952, 1152);
    bone(hip, 762, knee, 956, x, top, kx, ky, 682, 958);
  }
  leg(0);
  leg(1);
  ctx.save();
  ctx.translate(530, 450 + bounce);
  ctx.rotate(roll);
  ctx.translate(-530, -450);
  ctx.drawImage(sheet, 0, 0, 1254, 673, 0, 0, 1254, 673);
  ctx.drawImage(sheet, 0, 673, 141, 50, 0, 673, 141, 50);
  ctx.restore();
  leg(2);
  leg(3);
}

// Local camel v1. The scene player owns visibility, pause and fade timing.
export function createScene(canvas, sign, onFailure, initialElapsed = 0) {
  const ctx = canvas.getContext("2d");
  if (!ctx) {
    onFailure();
    return;
  }
  canvas.dataset.renderer = "camel-walk";
  const metrics = renderMetrics(canvas);
  const sheet = new Image();
  let elapsed = initialElapsed,
    last = 0,
    frame,
    ready = false,
    disposed = false;
  let playing = false,
    reduced = false;
  function render() {
    if (!ready || !canvas.width) return;
    const started = performance.now();
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    ctx.save();
    const scale = Math.min(canvas.width / 1100, canvas.height / 1000);
    ctx.translate(canvas.width / 2, canvas.height / 2);
    ctx.scale(scale, scale);
    ctx.imageSmoothingQuality = "high";
    drawCamel(ctx, sheet, reduced ? 3 : elapsed, sign.durationSeconds, reduced);
    ctx.restore();
    canvas.dataset.sceneTime = elapsed.toFixed(2);
    metrics.drawn(started);
  }
  function tick(now) {
    if (disposed) return;
    metrics.frame(now);
    if (last) elapsed += Math.min(now - last, 100) / 1000;
    last = now;
    render();
    frame = requestAnimationFrame(tick);
  }
  function setPlaying(active, staticPose = false) {
    if (disposed) return;
    metrics.resetFrameClock();
    cancelAnimationFrame(frame);
    playing = active && !staticPose;
    reduced = staticPose;
    last = 0;
    canvas.dataset.animationActive = String(playing);
    render();
    if (playing && ready) frame = requestAnimationFrame(tick);
  }
  const observer = new ResizeObserver(([entry]) => {
    const ratio = 2;
    canvas.width = Math.round(entry.contentRect.width * ratio);
    canvas.height = Math.round(entry.contentRect.height * ratio);
    render();
  });
  observer.observe(canvas);
  sheet.onload = () => {
    if (disposed) return;
    ready = true;
    setPlaying(playing, reduced);
  };
  sheet.onerror = () => {
    if (!disposed) onFailure();
  };
  sheet.src = "/assets/camel-walk-v1.webp";
  return {
    setPlaying,
    getElapsed: () => elapsed,
    dispose() {
      disposed = true;
      canvas.dataset.animationActive = "false";
      observer.disconnect();
      cancelAnimationFrame(frame);
      sheet.onload = sheet.onerror = null;
    },
  };
}
