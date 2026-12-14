import * as T from "three";

// Original procedural object studies. No human figures, sacred writing or remote assets.
const up = new T.Vector3(0, 1, 0);
const smooth = (a, b, x) => T.MathUtils.smoothstep(x, a, b);
export function buildModel(kind, eventId) {
  const root = new T.Group();
  const updates = [];
  const mat = (color, metalness = 0, roughness = 0.62) =>
    new T.MeshStandardMaterial({ color, metalness, roughness });
  const wood = mat("#724226"),
    bark = mat("#a26b3f"),
    leaf = mat("#53834a");
  const cream = mat("#f2e5cc"),
    dark = mat("#252925"),
    gold = mat("#ba9352", 0.7, 0.27);
  function mesh(
    geometry,
    material,
    parent = root,
    position = [0, 0, 0],
    scale = [1, 1, 1],
  ) {
    const m = new T.Mesh(geometry, material);
    m.position.set(...position);
    m.scale.set(...scale);
    parent.add(m);
    return m;
  }
  const ball = (r, material, parent = root, pos = [0, 0, 0], scale) =>
    mesh(new T.SphereGeometry(r, 20, 14), material, parent, pos, scale);
  const box = (w, h, d, material, parent = root, pos = [0, 0, 0]) =>
    mesh(new T.BoxGeometry(w, h, d), material, parent, pos);
  function rod(a, b, radius, material, parent = root) {
    const av = new T.Vector3(...a),
      bv = new T.Vector3(...b);
    const m = mesh(
      new T.CylinderGeometry(radius, radius, av.distanceTo(bv), 10),
      material,
      parent,
    );
    m.position.copy(av.add(bv).multiplyScalar(0.5));
    m.quaternion.setFromUnitVectors(
      up,
      new T.Vector3(...b).sub(new T.Vector3(...a)).normalize(),
    );
    return m;
  }
  function curve(points, radius, material, parent = root) {
    return mesh(
      new T.TubeGeometry(
        new T.CatmullRomCurve3(points.map((p) => new T.Vector3(...p))),
        40,
        radius,
        8,
        false,
      ),
      material,
      parent,
    );
  }
  function ground(color = "#d3c3a4") {
    const p = mesh(
      new T.CylinderGeometry(1.6, 1.52, 0.1, 48),
      mat(color),
      root,
      [0, -1, 0],
    );
    return p;
  }
  function bird(parent, hoopoe = false) {
    const b = new T.Group();
    parent.add(b);
    const cinnamon = mat(hoopoe ? "#bb7d49" : "#d7c6a5");
    ball(0.34, cinnamon, b, [0, 0, 0], [1.55, 1, 1]);
    ball(0.22, cinnamon, b, [0.43, 0.19, 0]);
    const beak = curve(
      [
        [0.58, 0.2, 0],
        [0.78, 0.17, 0],
        [0.96, 0.07, 0],
      ],
      0.027,
      dark,
      b,
    );
    beak.scale.setScalar(hoopoe ? 1 : 0.65);
    ball(0.033, dark, b, [0.49, 0.25, 0.185]);
    ball(0.033, dark, b, [0.49, 0.25, -0.185]);
    for (let i = 0; i < (hoopoe ? 7 : 2); i++) {
      const a = 0.3 + i * 0.17;
      const feather = rod(
        [0.37, 0.35, 0],
        [0.37 - Math.cos(a) * 0.35, 0.35 + Math.sin(a) * 0.45, 0],
        0.025,
        cinnamon,
        b,
      );
      const tip = ball(0.039, dark, b, [
        0.37 - Math.cos(a) * 0.35,
        0.35 + Math.sin(a) * 0.45,
        0,
      ]);
      if (!hoopoe) {
        feather.visible = false;
        tip.visible = false;
      }
    }
    for (let i = 0; i < 5; i++) {
      const tail = ball(
        0.13,
        i % 2 ? cream : dark,
        b,
        [-0.53 - i * 0.05, -0.03, (i - 2) * 0.072],
        [2.7, 0.32, 0.45],
      );
      tail.rotation.y = (i - 2) * 0.12;
    }
    const wings = [];
    for (const side of [-1, 1]) {
      const wing = new T.Group();
      wing.position.set(-0.07, 0.1, side * 0.16);
      b.add(wing);
      wings.push([wing, side]);
      for (let i = 0; i < 7; i++) {
        const f = ball(
          0.17,
          i % 2 ? cream : dark,
          wing,
          [-i * 0.07, -0.025, side * (0.12 + i * 0.105)],
          [2, 0.32, 1.5],
        );
        f.rotation.y = side * (0.12 + i * 0.07);
      }
    }
    updates.push((t) => {
      for (const [wing, side] of wings)
        wing.rotation.x = side * (0.2 + Math.sin(t * 9) * 0.75);
    });
    return b;
  }
  function mountain(parent = root, x = 0, scale = 1) {
    return mesh(
      new T.ConeGeometry(0.88, 1.55, 7),
      mat("#9a8871"),
      parent,
      [x, -0.2, 0],
      [scale, scale, scale],
    );
  }
  function book() {
    const b = new T.Group();
    root.add(b);
    b.rotation.set(0.28, 0, -0.08);
    for (const side of [-1, 1]) {
      const g = new T.Group();
      b.add(g);
      g.rotation.z = side * 0.15;
      box(0.88, 0.12, 1.12, mat("#224c3b"), g, [side * 0.45, 0, 0]);
      for (let i = 0; i < 5; i++)
        box(0.82, 0.014, 1.04, cream, g, [side * 0.44, 0.08 + i * 0.015, 0]);
    }
    rod([0, 0, -0.59], [0, 0, 0.59], 0.045, gold, b);
    updates.push((t) => {
      b.position.y = 0.08 + Math.sin(t * 1.3) * 0.05;
      b.rotation.y = Math.sin(t * 0.5) * 0.16;
    });
  }
  function water(color = "#318d9c", parted = false) {
    const w = mat(color, 0.26, 0.24);
    for (const side of [-1, 1])
      for (let i = 0; i < 9; i++) {
        const m = ball(
          0.25,
          w,
          root,
          [
            side * (parted ? 0.83 : 0.28) + Math.sin(i) * 0.1,
            -0.55,
            i * 0.28 - 1.1,
          ],
          [parted ? 1 : 2, parted ? 3.1 : 0.65, 1.05],
        );
        updates.push((t) => {
          m.position.y =
            (parted ? -0.42 : -0.55) + Math.sin(t * 2.3 + i * 0.8) * 0.08;
          m.scale.y = (parted ? 3.1 : 0.65) + Math.sin(t * 2 + i) * 0.12;
        });
      }
    if (parted) box(0.65, 0.08, 2.8, mat("#d5b984"), root, [0, -0.94, 0]);
  }
  function cloud() {
    const c = new T.Group();
    root.add(c);
    for (let i = 0; i < 7; i++)
      ball(
        0.34,
        cream,
        c,
        [(i - 3) * 0.28, 0.42 + Math.sin(i) * 0.13, Math.cos(i) * 0.18],
        [1.35, 0.8, 1],
      );
    updates.push((t) => (c.position.x = Math.sin(t * 0.7) * 0.12));
  }
  function plants(grain = false) {
    ground();
    for (let i = 0; i < 7; i++) {
      const g = new T.Group();
      root.add(g);
      g.position.set((i - 3) * 0.27, -0.95, Math.sin(i) * 0.2);
      rod([0, 0, 0], [0.08, 1.2, 0], 0.018, grain ? bark : leaf, g);
      for (let j = 0; j < 5; j++) {
        const v = ball(
          grain ? 0.1 : 0.22,
          grain ? mat("#d2ad54") : leaf,
          g,
          [(j % 2 ? 1 : -1) * 0.15, 0.4 + j * 0.13, 0],
          grain ? [0.7, 1.6, 0.5] : [1.4, 0.3, 0.7],
        );
        v.rotation.z = (j % 2 ? 1 : -1) * 0.45;
      }
      updates.push((t) => (g.rotation.z = Math.sin(t * 1.4 + i) * 0.06));
    }
  }
  if (kind === "hoopoe" || kind === "clay-bird" || kind === "birds") {
    const n = kind === "birds" ? 4 : 1;
    for (let i = 0; i < n; i++) {
      const b = bird(root, kind === "hoopoe");
      b.scale.setScalar(n === 1 ? 1 : 0.56);
      updates.push((t) => {
        const move = kind === "clay-bird" ? smooth(1.5, 4, t) : 1;
        b.position.set(
          Math.sin(t * 0.85 + i * 1.57) * 0.38,
          Math.sin(t * 1.7 + i) * 0.11 + (n > 1 ? (i - 1.5) * 0.35 : 0),
          Math.cos(t * 0.85 + i) * 0.16,
        );
        b.rotation.y = -0.35 + Math.cos(t * 0.85 + i) * 0.2;
        if (kind === "clay-bird") {
          b.position.y = -0.6 + move * 0.8;
          b.traverse((m) => {
            if (m.isMesh && m.material.color)
              m.material.color.lerp(
                new T.Color(move > 0.5 ? "#ddd2ba" : "#956d4e"),
                0.025,
              );
          });
        }
      });
    }
  } else if (kind === "staff") {
    const skin = mat("#7a6740", 0, 0.48);
    const jointGeo = new T.SphereGeometry(1, 12, 8),
      joints = [];
    for (let i = 0; i < 48; i++) joints.push(mesh(jointGeo, skin));
    const head = ball(0.14, skin, root, [0, 0, 0], [1.5, 0.65, 1.05]);
    const eyes = [
      ball(0.035, mat("#d4a932"), head, [0.06, 0.07, 0.1]),
      ball(0.035, mat("#d4a932"), head, [0.06, 0.07, -0.1]),
    ];
    eyes.forEach((e, i) =>
      ball(0.018, dark, e, [0, 0.012, i ? -0.008 : 0.008]),
    );
    const tongue = rod(
      [0.16, 0, 0],
      [0.37, -0.015, 0],
      0.009,
      mat("#a04337"),
      head,
    );
    updates.push((t) => {
      const phase = t % 9,
        morph = smooth(1.8, 5.2, phase);
      skin.color.set("#81512d").lerp(new T.Color("#777149"), morph);
      const point = (u) =>
        new T.Vector3(
          T.MathUtils.lerp(Math.sin(u * 2.8) * 0.13, (u - 0.5) * 2.6, morph),
          T.MathUtils.lerp(
            (u - 0.5) * 2.65,
            Math.sin(u * 8 - phase * 2.5) * 0.23 - 0.38,
            morph,
          ),
          Math.sin(u * 9 - phase * 2.5) * 0.14 * morph,
        );
      for (let i = 0; i < joints.length; i++) {
        const u = i / (joints.length - 1),
          p = point(u),
          d = point(Math.min(1, u + 0.02))
            .sub(point(Math.max(0, u - 0.02)))
            .normalize();
        const r = T.MathUtils.lerp(
          0.044,
          0.068 * (0.3 + 0.7 * Math.sin(u * Math.PI * 0.8)),
          morph,
        );
        joints[i].position.copy(p);
        joints[i].scale.set(r, 0.065, r);
        joints[i].quaternion.setFromUnitVectors(up, d);
      }
      head.position.copy(point(1));
      head.scale.set(1.1 * morph + 0.1, 0.7 * morph + 0.1, morph + 0.1);
      head.rotation.z = 0.2 * Math.cos(phase * 2.5);
      tongue.visible = morph > 0.75 && Math.sin(t * 8) > 0.5;
      eyes.forEach((e) => (e.visible = morph > 0.65));
    });
  } else if (kind === "fire") {
    ground("#b7a58b");
    for (let i = 0; i < 5; i++) {
      const r = rod(
        [-1, -0.83, (i - 2) * 0.16],
        [1, -0.83, (2 - i) * 0.16],
        0.07,
        wood,
      );
      r.rotation.y = i * 0.7;
    }
    for (let i = 0; i < 20; i++) {
      const orange = mat(
        i % 3 === 0 ? "#ffe9a3" : i % 2 ? "#ef7b24" : "#d84919",
      );
      orange.emissive.set(i % 2 ? "#b74b09" : "#8c2806");
      orange.emissiveIntensity = 0.35;
      const f = mesh(new T.ConeGeometry(0.17, 0.8, 8), orange, root, [
        Math.sin(i * 2.4) * 0.65,
        -0.4,
        Math.cos(i * 2.4) * 0.35,
      ]);
      updates.push((t) => {
        f.scale.y = 0.75 + Math.sin(t * 6 + i) * 0.28;
        f.position.y = -0.4 + Math.sin(t * 4 + i) * 0.06;
        f.rotation.z = Math.sin(t * 4.5 + i) * 0.18;
      });
    }
  } else if (kind === "ship") {
    water();
    const b = new T.Group();
    root.add(b);
    ball(0.65, wood, b, [0, -0.05, 0], [1.9, 0.65, 0.7]);
    for (let i = 0; i < 7; i++)
      box(1.88, 0.07, 0.09, bark, b, [0, 0.15, -0.32 + i * 0.107]);
    const cabin = box(0.9, 0.45, 0.62, bark, b, [0, 0.4, 0]);
    box(1.1, 0.07, 0.73, wood, b, [0, 0.66, 0]);
    for (let i = 0; i < 4; i++)
      box(0.11, 0.12, 0.025, dark, b, [-0.3 + i * 0.2, 0.43, 0.326]);
    cabin.rotation.y = 0;
    updates.push((t) => {
      b.rotation.z = Math.sin(t * 1.4) * 0.065;
      b.position.y = Math.sin(t * 1.8) * 0.055;
    });
  } else if (kind === "sea" || kind === "red-water") {
    water(kind === "red-water" ? "#8f392f" : "#338c9c", kind === "sea");
  } else if (kind === "spring") {
    ground();
    const rock = ball(0.55, mat("#998d7b"), root, [0, -0.57, 0], [1.3, 0.8, 1]);
    rock.rotation.y = 0.6;
    for (let i = 0; i < 12; i++) {
      const angle = (i * Math.PI) / 6;
      curve(
        [
          [0, -0.2, 0],
          [Math.cos(angle) * 0.55, 0.12, Math.sin(angle) * 0.55],
          [Math.cos(angle) * 1.15, -0.85, Math.sin(angle) * 1.15],
        ],
        0.026,
        mat("#4aabb4", 0.2, 0.2),
      );
      const d = ball(0.045, mat("#88c9d1", 0.1, 0.2));
      updates.push((t) => {
        const f = (t * 0.8 + i * 0.08) % 1;
        d.position.set(
          Math.cos(angle) * f * 1.15,
          -0.22 + Math.sin(f * Math.PI) * 0.45 - f * 0.65,
          Math.sin(angle) * f * 1.15,
        );
      });
    }
  } else if (kind === "camel" || kind === "ram") {
    ground();
    const a = new T.Group();
    root.add(a);
    const fur = mat(kind === "camel" ? "#b58d5d" : "#e5d8bd");
    ball(0.4, fur, a, [0, -0.17, 0], [1.8, 0.9, 0.8]);
    if (kind === "camel") ball(0.3, fur, a, [-0.1, 0.14, 0], [1, 0.9, 0.8]);
    rod([0.47, -0.2, 0], [0.68, 0.64, 0], 0.12, fur, a);
    ball(0.2, fur, a, [0.83, 0.67, 0], [1.35, 0.75, 0.7]);
    ball(0.028, dark, a, [0.89, 0.73, 0.14]);
    for (const x of [-0.48, 0.43])
      for (const z of [-0.23, 0.23])
        rod([x, -0.35, z], [x, -0.9, z], 0.045, fur, a);
    if (kind === "ram")
      for (const z of [-0.17, 0.17])
        mesh(new T.TorusGeometry(0.16, 0.04, 8, 20, Math.PI * 1.65), bark, a, [
          0.71,
          0.79,
          z,
        ]);
    updates.push((t) => {
      a.position.y = Math.sin(t * 1.7) * 0.015;
      a.rotation.y = 0.13 + Math.sin(t * 0.6) * 0.08;
    });
  } else if (kind === "fish") {
    water();
    const f = new T.Group();
    root.add(f);
    const blue = mat("#476d78", 0.12, 0.32);
    ball(0.45, blue, f, [0, 0, 0], [2.1, 0.8, 0.85]);
    ball(0.033, dark, f, [0.7, 0.12, 0.28]);
    const tail = mesh(
      new T.ConeGeometry(0.35, 0.6, 3),
      blue,
      f,
      [-0.97, 0, 0],
      [1, 0.65, 0.7],
    );
    tail.rotation.z = Math.PI / 2;
    const fin = mesh(
      new T.ConeGeometry(0.2, 0.42, 3),
      blue,
      f,
      [0, 0.4, 0],
      [1, 1, 0.2],
    );
    fin.rotation.z = 0.5;
    updates.push((t) => {
      f.position.set(Math.sin(t * 0.8) * 0.22, Math.sin(t * 1.1) * 0.1, 0);
      f.rotation.y = Math.sin(t * 1.5) * 0.15;
      tail.rotation.y = Math.sin(t * 4) * 0.3;
    });
  } else if (kind === "plant" || kind === "grain") {
    plants(kind === "grain");
  } else if (kind === "metal" || kind === "copper") {
    ground();
    if (kind === "metal") {
      const silver = mat("#a9aca5", 0.86, 0.27),
        pieces = [];
      for (let i = 0; i < 30; i++)
        pieces.push(
          mesh(new T.CylinderGeometry(0.065, 0.065, 0.11, 10), silver),
        );
      updates.push((t) => {
        const b = (Math.sin(t * 0.8) + 1) * 0.5;
        pieces.forEach((p, i) => {
          const u = i / 29,
            a = (u - 0.5) * Math.PI * b * 1.25;
          p.position.set(
            Math.sin(a) * (1.1 / Math.max(0.25, b)),
            Math.cos(a) * 0.8 - 0.4,
            0,
          );
          p.rotation.z = -a;
        });
      });
    } else {
      ball(0.58, mat("#805842"), root, [0, -0.68, 0], [2.2, 0.3, 1.5]);
      const copper = mat("#c97539", 0.8, 0.23);
      curve(
        [
          [0, 0.9, 0],
          [0.1, 0.25, 0],
          [0, -0.6, 0.1],
        ],
        0.12,
        copper,
      );
      for (let i = 0; i < 6; i++) {
        const d = ball(0.085, copper);
        updates.push((t) =>
          d.position.set(
            0.04 * Math.sin(i),
            0.8 - ((t * 0.5 + i * 0.15) % 1) * 1.5,
            0.1,
          ),
        );
      }
    }
  } else if (kind === "mountain") {
    const m = mountain();
    mountain(root, -0.9, 0.55);
    mountain(root, 0.9, 0.65);
    updates.push((t) => {
      m.position.y =
        -0.2 +
        (eventId.includes("raised")
          ? (0.5 + 0.5 * Math.sin(t * 0.9)) * 0.5
          : 0);
      m.rotation.z = eventId.includes("speech") ? Math.sin(t * 14) * 0.015 : 0;
    });
    if (eventId.includes("glorification")) {
      const b = bird(root);
      b.scale.setScalar(0.42);
      updates.push((t) =>
        b.position.set(Math.sin(t) * 0.8, 0.65 + Math.cos(t) * 0.15, 0.1),
      );
    }
  } else if (kind === "cradle") {
    const b = new T.Group();
    root.add(b);
    box(1.5, 0.12, 0.75, wood, b, [0, -0.35, 0]);
    box(1.35, 0.08, 0.6, cream, b, [0, -0.24, 0]);
    for (const x of [-0.78, 0.78]) {
      box(0.1, 0.75, 0.88, bark, b, [x, -0.05, 0]);
      for (const z of [-0.43, 0.43]) ball(0.09, wood, b, [x, 0.38, z]);
    }
    for (const z of [-0.43, 0.43]) {
      rod([-0.75, 0.2, z], [0.75, 0.2, z], 0.045, bark, b);
      for (let i = 0; i < 7; i++)
        rod(
          [-0.6 + i * 0.2, -0.32, z],
          [-0.6 + i * 0.2, 0.2, z],
          0.022,
          bark,
          b,
        );
    }
    for (const x of [-0.58, 0.58])
      curve(
        [
          [x, -0.85, -0.65],
          [x, -0.7, 0],
          [x, -0.85, 0.65],
        ],
        0.06,
        wood,
        b,
      );
    updates.push((t) => (b.rotation.x = Math.sin(t * 1.8) * 0.06));
  } else if (kind === "shirt") {
    const g = new T.Group();
    root.add(g);
    const cloth = mat("#d8c6a0", 0, 0.9);
    box(0.85, 1.25, 0.12, cloth, g);
    for (const side of [-1, 1]) {
      const s = box(0.5, 0.43, 0.14, cloth, g, [side * 0.57, 0.35, 0]);
      s.rotation.z = side * -0.35;
    }
    mesh(
      new T.TorusGeometry(0.15, 0.04, 8, 24, Math.PI),
      cream,
      g,
      [0, 0.6, 0.07],
    );
    for (let i = 0; i < 6; i++)
      rod(
        [-0.32 + i * 0.13, -0.62, 0.067],
        [-0.32 + i * 0.13, 0.35, 0.067],
        0.012,
        mat("#b5a27f"),
        g,
      );
    updates.push((t) => {
      g.rotation.y = Math.sin(t * 1.1) * 0.15;
      g.rotation.z = Math.sin(t * 0.7) * 0.03;
    });
  } else if (kind === "throne") {
    const g = new T.Group();
    root.add(g);
    const fabric = mat("#476150");
    box(1, 0.2, 0.85, gold, g, [0, -0.3, 0]);
    box(0.86, 0.12, 0.75, fabric, g, [0, -0.15, 0]);
    box(0.98, 1.1, 0.15, gold, g, [0, 0.25, -0.38]);
    box(0.75, 0.8, 0.06, fabric, g, [0, 0.25, -0.28]);
    for (const x of [-0.4, 0.4])
      for (const z of [-0.3, 0.3])
        rod([x, -0.3, z], [x, -0.9, z], 0.045, gold, g);
    for (const x of [-0.57, 0.57]) {
      rod([x, -0.3, 0.27], [x, 0.25, 0.27], 0.045, gold, g);
      rod([x, 0.25, 0.27], [x, 0.25, -0.4], 0.055, gold, g);
    }
    updates.push((t) => (g.rotation.y = Math.sin(t * 0.5) * 0.13));
  } else if (kind === "scales") {
    rod([0, -0.8, 0], [0, 0.8, 0], 0.045, gold);
    box(0.6, 0.12, 0.6, wood, root, [0, -0.9, 0]);
    const arm = new T.Group();
    arm.position.y = 0.65;
    root.add(arm);
    rod([-1, 0, 0], [1, 0, 0], 0.035, gold, arm);
    for (const x of [-0.85, 0.85]) {
      const pan = mesh(
        new T.SphereGeometry(
          0.32,
          24,
          12,
          0,
          Math.PI * 2,
          Math.PI / 2,
          Math.PI / 2,
        ),
        gold,
        arm,
        [x, -0.65, 0],
        [1, 0.4, 1],
      );
      for (const z of [-0.22, 0.22])
        rod([x, 0, 0], [x, -0.65, z], 0.012, gold, arm);
      pan.rotation.x = Math.PI;
    }
    updates.push((t) => (arm.rotation.z = Math.sin(t * 1.1) * 0.07));
  } else if (kind === "ant" || kind === "locusts") {
    ground();
    const n = kind === "ant" ? 1 : 5;
    for (let i = 0; i < n; i++) {
      const g = new T.Group();
      root.add(g);
      g.scale.setScalar(n === 1 ? 1 : 0.48);
      const insect = mat(kind === "ant" ? "#65432e" : "#8b9753");
      for (let j = 0; j < 3; j++)
        ball(0.2, insect, g, [(j - 1) * 0.34, -0.35, 0], [1.2, 0.85, 0.8]);
      for (const side of [-1, 1])
        for (let j = 0; j < 3; j++) {
          const leg = rod(
            [j * 0.2 - 0.2, -0.36, side * 0.1],
            [j * 0.3 - 0.4, -0.75, side * 0.52],
            0.018,
            insect,
            g,
          );
          updates.push((t) => (leg.rotation.y = Math.sin(t * 6 + j) * 0.14));
        }
      for (const side of [-1, 1])
        rod(
          [0.45, -0.25, side * 0.07],
          [0.72, -0.07, side * 0.19],
          0.015,
          insect,
          g,
        );
      if (kind === "locusts")
        for (const side of [-1, 1])
          ball(
            0.25,
            mat("#bab98b"),
            g,
            [-0.12, -0.18, side * 0.16],
            [1.7, 0.18, 0.5],
          );
      updates.push((t) =>
        g.position.set(
          Math.sin(t * 0.5 + i) * 0.65,
          kind === "ant" ? 0.1 : 0.4 + Math.sin(t * 2 + i) * 0.16,
          Math.cos(i) * 0.3,
        ),
      );
    }
  } else if (kind === "frogs") {
    ground();
    const g = new T.Group();
    root.add(g);
    const frog = mat("#68884b");
    ball(0.4, frog, g, [0, -0.4, 0], [1.5, 0.8, 0.9]);
    ball(0.27, frog, g, [0.45, -0.22, 0], [1, 0.7, 1]);
    for (const z of [-0.2, 0.2]) {
      ball(0.11, frog, g, [0.48, -0.05, z]);
      ball(0.045, dark, g, [0.55, -0.025, z]);
      rod([-0.4, -0.55, z], [-0.75, -0.8, z * 2], 0.08, frog, g);
    }
    updates.push((t) => {
      g.position.y = Math.max(0, Math.sin(t * 2)) * 0.3;
      g.rotation.z = Math.sin(t * 2) * 0.05;
    });
  } else if (kind === "moon" || kind === "nights") {
    const moon = mat("#e0dcc8", 0.05, 0.9);
    const n = kind === "nights" ? 3 : 2;
    for (let i = 0; i < n; i++) {
      const m =
        kind === "moon"
          ? mesh(new T.SphereGeometry(0.73, 32, 20, i * Math.PI, Math.PI), moon)
          : ball(0.31, moon, root, [(i - 1) * 0.85, 0.1, 0]);
      if (kind === "moon")
        updates.push(
          (t) => (m.position.x = (i ? 1 : -1) * smooth(1.2, 4.5, t % 7) * 0.31),
        );
    }
  } else if (
    kind === "building" ||
    kind === "architecture" ||
    kind === "night-journey"
  ) {
    ground();
    if (kind === "night-journey") {
      box(0.85, 0.72, 0.75, mat("#303531"), root, [-0.65, -0.6, 0]);
      box(0.87, 0.06, 0.77, gold, root, [-0.65, -0.38, 0]);
      box(0.8, 0.55, 0.7, mat("#bcb08e"), root, [0.65, -0.7, 0]);
      ball(0.38, mat("#b3a27e"), root, [0.65, -0.36, 0], [1, 0.65, 1]);
      const light = ball(0.06, cream);
      updates.push((t) => {
        const p = (t % 7) / 7;
        light.position.set(-0.65 + p * 1.3, Math.sin(p * Math.PI) * 0.8, -0.1);
      });
    } else {
      for (let level = 0; level < 4; level++)
        for (let i = 0; i < 5; i++) {
          const b = box(
            0.35,
            0.2,
            0.6,
            mat(i % 2 ? "#ad9b7c" : "#bfb090"),
            root,
            [(i - 2) * 0.36, -0.85 + level * 0.21, 0],
          );
          if (kind === "building")
            updates.push(
              (t) =>
                (b.position.y =
                  -0.85 +
                  level * 0.21 +
                  Math.max(0, 1 - (t % 6) / (0.8 + level * 0.7)) * 1.2),
            );
        }
      if (kind === "architecture")
        for (const x of [-0.9, 0.9])
          rod([x, -0.95, -0.3], [x, 0.9, -0.3], 0.12, cream);
    }
  } else if (kind === "table") {
    box(1.8, 0.14, 1, wood, root, [0, -0.15, 0]);
    for (const x of [-0.7, 0.7])
      for (const z of [-0.35, 0.35])
        rod([x, -0.2, z], [x, -0.9, z], 0.045, wood);
    for (const x of [-0.5, 0.5])
      mesh(new T.CylinderGeometry(0.26, 0.2, 0.07, 28), cream, root, [
        x,
        -0.03,
        0,
      ]);
    updates.push((t) => (root.rotation.y = Math.sin(t * 0.5) * 0.12));
  } else if (kind === "cloud" || kind === "rain") {
    cloud();
    ground("#aaad94");
    if (kind === "rain")
      for (let i = 0; i < 22; i++) {
        const d = ball(0.025, mat("#6dabb3"), root, [0, 0, 0], [1, 2.4, 1]);
        updates.push((t) =>
          d.position.set(
            Math.sin(i * 3) * 1.1,
            0.3 - ((t * 0.8 + i * 0.1) % 1) * 1.3,
            Math.cos(i * 2) * 0.5,
          ),
        );
      }
  } else if (kind === "wood") {
    rod([0, -0.9, 0], [0.2, 0.9, 0], 0.085, wood);
    const insect = ball(0.065, dark);
    updates.push((t) =>
      insect.position.set(0.07, -0.7 + ((t * 0.1) % 1.3), 0.08),
    );
  } else if (kind === "wind") {
    for (let i = 0; i < 7; i++) {
      const line = curve(
        [
          [-1, -0.5 + i * 0.17, 0],
          [-0.4, -0.42 + i * 0.17, 0.2],
          [0.4, -0.55 + i * 0.17, 0],
          [1, -0.4 + i * 0.17, -0.2],
        ],
        0.018,
        mat("#9caea3"),
      );
      updates.push((t) => {
        line.position.x = Math.sin(t * 1.5 + i * 0.2) * 0.22;
        line.position.z = Math.cos(t + i) * 0.08;
      });
    }
    for (let i = 0; i < 4; i++) {
      const l = ball(0.12, leaf, root, [0, 0, 0], [1.7, 0.2, 0.65]);
      updates.push((t) => {
        l.position.set(
          Math.sin(t + i) * 0.9,
          Math.cos(t * 1.4 + i) * 0.5,
          Math.cos(t + i) * 0.3,
        );
        l.rotation.y = t;
      });
    }
  } else if (kind === "stones") {
    ground("#baa88a");
    for (let i = 0; i < 6; i++) {
      const rock = mesh(
        new T.DodecahedronGeometry(0.22 + i * 0.02),
        mat(i % 2 ? "#95836a" : "#b9a484"),
        root,
        [
          ((i % 3) - 1) * 0.65,
          -0.55 + Math.floor(i / 3) * 0.45,
          Math.sin(i) * 0.2,
        ],
      );
      rock.rotation.set(i * 0.5, i * 0.8, 0);
      rock.scale.set(1, 0.85, 1.2);
      updates.push((t) => {
        rock.position.y =
          -0.6 + Math.floor(i / 3) * 0.45 + Math.sin(t + i) * 0.035;
      });
    }
  } else if (kind === "book") {
    book();
  } else {
    // Abstract light for matters whose physical depiction is not established.
    const c = kind === "stars" ? "#bd9652" : "#d7c596";
    for (let i = 0; i < 9; i++) {
      const m = mesh(
        new T.OctahedronGeometry(i === 0 ? 0.27 : 0.075),
        mat(c, 0.4, 0.32),
      );
      updates.push((t) => {
        const a = t * 0.4 + i * 0.9;
        m.position.set(
          i ? Math.cos(a) * 0.8 : 0,
          i ? Math.sin(a) * 0.65 : 0,
          Math.sin(a * 0.5) * 0.2,
        );
        m.rotation.y = t * 0.4;
        m.rotation.z = t * 0.2;
      });
    }
  }
  root.rotation.y = -0.25;
  return { root, update: (t) => updates.forEach((fn) => fn(t)) };
}
