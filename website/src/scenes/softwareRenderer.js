import * as T from "three";

// Small projected-mesh renderer for browsers without WebGL. These are the same
// 3D geometries, camera and articulated motion, not animated flat posters.
export class SoftwareRenderer {
  constructor(canvas) {
    this.canvas = canvas;
    this.context = canvas.getContext("2d");
    this.ratio = 1;
    if (!this.context) throw new Error("Canvas unavailable");
    this.type = "software-3d";
  }
  setPixelRatio(r) {
    this.ratio = Math.min(r, 1.25);
  }
  setClearColor() {}
  setSize(w, h) {
    this.canvas.width = Math.round(w * this.ratio);
    this.canvas.height = Math.round(h * this.ratio);
  }
  render(scene, camera) {
    const ctx = this.context,
      w = this.canvas.width,
      h = this.canvas.height;
    ctx.clearRect(0, 0, w, h);
    scene.updateMatrixWorld(true);
    camera.updateMatrixWorld(true);
    const viewProjection = new T.Matrix4().multiplyMatrices(
      camera.projectionMatrix,
      camera.matrixWorldInverse,
    );
    const p = new T.Vector3(),
      a = new T.Vector3(),
      b = new T.Vector3(),
      c = new T.Vector3(),
      normal = new T.Vector3();
    const light = new T.Vector3(-0.45, 0.8, 0.7).normalize(),
      faces = [];
    scene.traverse((o) => {
      if (!o.isMesh || !o.visible || !o.parent?.visible) return;
      const material = Array.isArray(o.material) ? o.material[0] : o.material;
      const pos = o.geometry.attributes.position,
        index = o.geometry.index;
      const transform = new T.Matrix4().multiplyMatrices(
          viewProjection,
          o.matrixWorld,
        ),
        projected = [];
      for (let i = 0; i < pos.count; i++) {
        p.fromBufferAttribute(pos, i).applyMatrix4(transform);
        projected.push([(0.5 + p.x * 0.5) * w, (0.5 - p.y * 0.5) * h, p.z]);
      }
      const count = index ? index.count : pos.count;
      for (let i = 0; i < count; i += 3) {
        const ia = index ? index.getX(i) : i,
          ib = index ? index.getX(i + 1) : i + 1,
          ic = index ? index.getX(i + 2) : i + 2;
        const pa = projected[ia],
          pb = projected[ib],
          pc = projected[ic];
        if (pa[2] > 1 || pb[2] > 1 || pc[2] > 1) continue;
        const area =
          (pb[0] - pa[0]) * (pc[1] - pa[1]) - (pb[1] - pa[1]) * (pc[0] - pa[0]);
        if (area >= 0 && material.side !== T.DoubleSide) continue;
        a.fromBufferAttribute(pos, ia).applyMatrix4(o.matrixWorld);
        b.fromBufferAttribute(pos, ib).applyMatrix4(o.matrixWorld).sub(a);
        c.fromBufferAttribute(pos, ic).applyMatrix4(o.matrixWorld).sub(a);
        normal.crossVectors(b, c).normalize();
        const color = material.color.clone().convertLinearToSRGB();
        const shade = 0.62 + Math.max(0, normal.dot(light)) * 0.38;
        const rgb = [color.r, color.g, color.b].map((n) =>
          Math.round(Math.min(1, n * shade) * 255),
        );
        faces.push({
          p: [pa, pb, pc],
          z: (pa[2] + pb[2] + pc[2]) / 3,
          color: `rgb(${rgb.join(",")})`,
        });
      }
    });
    faces.sort((a, b) => b.z - a.z);
    // Contact shadow provides depth without an expensive secondary render pass.
    const shadow = ctx.createRadialGradient(
      w * 0.5,
      h * 0.76,
      0,
      w * 0.5,
      h * 0.76,
      w * 0.3,
    );
    shadow.addColorStop(0, "rgba(69,63,44,.13)");
    shadow.addColorStop(1, "rgba(69,63,44,0)");
    ctx.save();
    ctx.translate(0, h * 0.4);
    ctx.scale(1, 0.5);
    ctx.fillStyle = shadow;
    ctx.fillRect(0, 0, w, h);
    ctx.restore();
    for (const f of faces) {
      ctx.beginPath();
      ctx.moveTo(f.p[0][0], f.p[0][1]);
      ctx.lineTo(f.p[1][0], f.p[1][1]);
      ctx.lineTo(f.p[2][0], f.p[2][1]);
      ctx.closePath();
      ctx.fillStyle = f.color;
      ctx.fill();
    }
  }
  dispose() {
    this.context.clearRect(0, 0, this.canvas.width, this.canvas.height);
  }
}
