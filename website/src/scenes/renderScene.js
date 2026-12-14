import * as T from "three";
import { buildModel } from "./models.js";
import { SoftwareRenderer } from "./softwareRenderer.js";

export function createScene(canvas, sign, onFailure, initialElapsed = 0) {
  let renderer;
  try {
    const context = canvas.getContext("webgl2", {
      alpha: true,
      antialias: true,
      powerPreference: "low-power",
    });
    renderer = context
      ? new T.WebGLRenderer({
          canvas,
          context,
          alpha: true,
          antialias: true,
          powerPreference: "low-power",
        })
      : new SoftwareRenderer(canvas);
    canvas.dataset.renderer = context ? "webgl" : "software-3d";
  } catch {
    onFailure();
    return null;
  }
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.5));
  renderer.setClearColor(0x000000, 0);
  renderer.outputColorSpace = T.SRGBColorSpace;
  renderer.toneMapping = T.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.25;
  const scene = new T.Scene();
  const camera = new T.PerspectiveCamera(36, 1, 0.1, 30);
  camera.position.set(1.8, 1.9, 5.7);
  camera.zoom = 1.18;
  camera.updateProjectionMatrix();
  camera.lookAt(0, -0.04, 0);
  scene.add(new T.HemisphereLight(0xfff7df, 0x657c70, 3.2));
  const key = new T.DirectionalLight(0xfff3df, 4.2);
  key.position.set(-3, 5, 4);
  scene.add(key);
  const rim = new T.DirectionalLight(0xd5e8ef, 2);
  rim.position.set(3, 2, -3);
  scene.add(rim);
  const model = buildModel(sign.scene, sign.id);
  scene.add(model.root);
  let disposed = false,
    frame = 0,
    elapsed = initialElapsed,
    last = 0,
    lastDraw = 0;
  const render = () => {
    model.update(elapsed);
    renderer.render(scene, camera);
    canvas.dataset.sceneTime = elapsed.toFixed(2);
  };
  const resize = () => {
    const { width, height } = canvas.getBoundingClientRect();
    if (!width || !height) return;
    renderer.setSize(width, height, false);
    camera.aspect = width / height;
    camera.updateProjectionMatrix();
    render();
  };
  const observer = new ResizeObserver(resize);
  observer.observe(canvas);
  const tick = (now) => {
    if (disposed) return;
    if (last) elapsed += Math.min((now - last) / 1000, 0.1);
    last = now;
    if (now - lastDraw >= 1000 / (renderer.type === "software-3d" ? 18 : 30)) {
      render();
      lastDraw = now;
    }
    frame = requestAnimationFrame(tick);
  };
  let wasStatic = false;
  function setPlaying(playing, staticPose = false) {
    cancelAnimationFrame(frame);
    frame = 0;
    last = 0;
    canvas.dataset.animationActive = String(playing);
    if (wasStatic && !staticPose) elapsed = 0;
    wasStatic = staticPose;
    if (staticPose) {
      elapsed = sign.durationSeconds * 0.72;
      render();
    }
    if (playing) frame = requestAnimationFrame(tick);
  }
  const lost = (e) => {
    e.preventDefault();
    setPlaying(false);
    onFailure();
  };
  canvas.addEventListener("webglcontextlost", lost);
  resize();
  return {
    setPlaying,
    getElapsed: () => elapsed,
    dispose() {
      disposed = true;
      cancelAnimationFrame(frame);
      observer.disconnect();
      canvas.removeEventListener("webglcontextlost", lost);
      const geometries = new Set(),
        materials = new Set();
      scene.traverse((o) => {
        if (o.geometry) geometries.add(o.geometry);
        if (o.material)
          (Array.isArray(o.material) ? o.material : [o.material]).forEach((m) =>
            materials.add(m),
          );
      });
      geometries.forEach((g) => g.dispose());
      materials.forEach((m) => m.dispose());
      renderer.dispose();
      renderer.forceContextLoss?.();
    },
  };
}
