// Local v1: each sheet contains four columns by three rows of isolated artwork.
import { renderMetrics } from "./renderMetrics.js";
const sheets = {
  a: "book ship wave cloud mountain rock base scales shirt grain cradle throne",
  b: "ram whale plant locust frog ant doveUp doveDown hoopUp hoopDown hoopBody wing",
  c: "palace table moon crescent iron copper staff head tree log termite feather",
  d: "fire flame coal spring bowl splash stone leaf sanctuary town sky palm",
  f: "jasmine fruit dew shoot scroll thread blossom crystal house block fish beetle",
};
const cells = new Map();
for (const [sheet, list] of Object.entries(sheets))
  list
    .split(" ")
    .forEach((name, i) =>
      cells.set(name, [
        sheet,
        (i % 4) * 384,
        Math.round((Math.floor(i / 4) * 1024) / 3),
      ]),
    );
const images = new Map();
function load(sheet) {
  if (!images.has(sheet)) {
    const image = new Image();
    image.src = "/assets/journey-" + sheet + "-v1.webp";
    images.set(
      sheet,
      image
        .decode()
        .then(() => image)
        .catch((err) => {
          images.delete(sheet);
          throw err;
        }),
    );
  }
  return images.get(sheet);
}
const { sin, cos, PI } = Math,
  tau = PI * 2;
const clamp = (v) => Math.min(1, Math.max(0, v));
function ease(v) {
  const u = clamp(v);
  return u * u * (3 - 2 * u);
}
function layer(ctx, fn) {
  ctx.save();
  fn();
  ctx.restore();
}
function path(ctx, points, stroke, width) {
  ctx.beginPath();
  for (const [x, y] of points) ctx.lineTo(x, y);
  ctx.lineCap = "round";
  ctx.lineJoin = "round";
  ctx.strokeStyle = stroke;
  ctx.lineWidth = width;
  ctx.stroke();
}
function paint(ctx, art, sign, t) {
  const { scene, id, durationSeconds: duration } = sign;
  const u = clamp(t / duration),
    wave = sin(t * 2.3),
    sway = sin(t * 1.6);
  const sprite = (
    name,
    x,
    y,
    w,
    h = (w * 341) / 384,
    r = 0,
    a = 1,
    flip = false,
  ) => {
    const [key, sx, sy] = cells.get(name);
    layer(ctx, () => {
      ctx.translate(x, y);
      ctx.rotate(r);
      ctx.scale(flip ? -1 : 1, 1);
      ctx.globalAlpha *= clamp(a);
      ctx.drawImage(art[key], sx, sy, 384, 341, -w / 2, -h / 2, w, h);
    });
  };
  function glow(x, y, w, h, color, alpha) {
    layer(ctx, () => {
      ctx.translate(x, y);
      ctx.scale(w, h);
      const g = ctx.createRadialGradient(0, 0, 0, 0, 0, 1);
      g.addColorStop(0, color);
      g.addColorStop(
        1,
        color === "white" || color === "#fff" ? "#ffffff00" : color + "00",
      );
      ctx.globalAlpha *= clamp(alpha);
      ctx.fillStyle = g;
      ctx.fillRect(-1, -1, 2, 2);
    });
  }
  function shadow(y, w = 64, x = 0) {
    glow(x, y, w, 6, "#633613", 0.32);
  }
  function sparks(x = 0, y = 0, w = 60, h = 60, n = 17, color = "#cf8624") {
    for (let i = 0; i < n; i++) {
      const v = (i * 0.618 + t * 0.26) % 1,
        px = x + sin(i * 23.1) * w + 4 * sin(i + t * 2),
        py = y + h * (0.5 - v);
      const size = (i % 4 === 0 ? 3.3 : 1.4) * sin(v * PI);
      layer(ctx, () => {
        ctx.translate(px, py);
        ctx.rotate(t * 0.35 + i);
        ctx.fillStyle = color;
        ctx.beginPath();
        for (let j = 0; j < 8; j++) {
          const d = j % 2 ? size * 0.28 : size;
          ctx.lineTo(d * cos((j * PI) / 4), d * sin((j * PI) / 4));
        }
        ctx.fill();
      });
    }
  }
  function ripples(x, y, w, color = "#327d86") {
    for (let i = 0; i < 3; i++) {
      const p = (i / 3 + t * 0.73) % 1;
      layer(ctx, () => {
        ctx.globalAlpha *= 0.76 * (1 - p);
        ctx.strokeStyle = color;
        ctx.lineWidth = 1.3 - p;
        ctx.beginPath();
        ctx.ellipse(x, y, w * p, 7 * p, 0, 0, tau);
        ctx.stroke();
      });
    }
  }
  function breeze(y = 0) {
    for (let i = 0; i < 4; i++) {
      const v = (t * 0.37 + i / 4) % 1;
      sprite(
        "leaf",
        v * 148 - 74,
        y + 16 * sin(t * 2 + i * 4) + i * 8 - 14,
        16 + i * 2,
        14 + i * 2,
        5 * v + i,
        sin(v * PI),
      );
    }
  }
  function dove(x, y, w, phase) {
    const flap = sin(phase);
    sprite(
      flap > 0 ? "doveUp" : "doveDown",
      x,
      y - flap * w * 0.075,
      w,
      w * (0.55 + 0.34 * Math.abs(flap)),
      0.08 * flap,
    );
  }
  function water(y) {
    for (let i = 0; i < 3; i++)
      sprite(
        "wave",
        -46 + 46 * i + 5 * sin(t * 2 + i),
        y + 4 * sin(3 * t + i),
        83,
        39,
        0,
        0.9,
        i === 1,
      );
  }
  switch (scene) {
    case "book": {
      const scroll = ["ilyas-call", "muhammad-jinn"].includes(id);
      shadow(44);
      glow(0, -12, 83, 66, "#ffd776", 0.53 + 0.15 * wave);
      if (scroll) sprite("scroll", 0, 0, 144, 122, -0.13 + 0.05 * sway);
      else {
        sprite("book", 0, 9, 158, 127);
        const turn = (t * 0.45) % 1,
          angle = turn * PI;
        layer(ctx, () => {
          ctx.translate(0, 34);
          ctx.scale(-cos(angle), 1);
          ctx.fillStyle = "#f6dfaa";
          ctx.strokeStyle = "#b88538";
          ctx.lineWidth = 0.55;
          ctx.beginPath();
          ctx.moveTo(0, 0);
          ctx.quadraticCurveTo(
            24,
            -10 - 26 * sin(angle),
            65,
            -5 - 33 * sin(angle),
          );
          ctx.lineTo(57, -59 - 32 * sin(angle));
          ctx.quadraticCurveTo(22, -72 - 23 * sin(angle), 0, -58);
          ctx.closePath();
          ctx.fill();
          ctx.stroke();
        });
      }
      sparks(0, -34, 49, 65);
      if (["adam-names", "yahya-childhood", "dawud-zabur-rule"].includes(id))
        sprite("feather", 30 + 10 * sway, -28 + 5 * wave, 61, 69, 0.12 * sway);
      break;
    }
    case "light": {
      const symbol = {
        "idris-raised": "feather",
        "ishaq-announced": "blossom",
        "ayyub-family": "tree",
        "musa-hand": null,
        "musa-slain-revived": "shoot",
        "musa-lightning-revived": "shoot",
        "zakariya-yahya-birth": "jasmine",
        "isa-healing": "dew",
        "isa-dead": "shoot",
        "isa-birth": "jasmine",
        "isa-raised": "feather",
        "muhammad-major-vision": "sky",
      }[id];
      const rise = symbol === "feather",
        grow = symbol === "shoot";
      const y = rise ? 32 - 66 * ease(u) : 4 * wave;
      if (id === "musa-lightning-revived")
        sprite("cloud", 0, -44, 100, 68, 0, 1 - ease(u * 2));
      const size = grow ? 48 + 85 * ease(u * 1.7) : 136;
      glow(0, y, 90, 86, "#ffbc38", 0.59 + 0.12 * wave);
      if (symbol)
        sprite(
          symbol,
          0,
          grow ? 55 - size * 0.4 : y,
          size,
          size * 0.89,
          0.055 * sway,
        );
      else {
        for (let i = 0; i < 22; i++)
          layer(ctx, () => {
            ctx.rotate((i * tau) / 22 + t * 0.08);
            glow(0, -28, 4, 45 + 12 * sin(i + t * 3), "#fff", 0.92);
          });
        glow(0, 0, 42, 42, "white", 1);
      }
      sparks(0, y, 56, 92, 24, symbol === "sky" ? "#fff7ce" : "#c28122");
      break;
    }
    case "stars": {
      sprite("sky", 0, 0, 172, 146, 0.08 * sway);
      sparks(0, 0, 63, 95, 39, "#ffedb7");
      const token = {
        "muhammad-dream": "sanctuary",
        "muhammad-secret": "scroll",
        "muhammad-romans": "palace",
        "muhammad-badr": "palm",
        "muhammad-defeat": "stone",
        "nuh-revealed-future": "ship",
      }[id];
      sprite(
        token,
        0,
        14 + 4 * wave,
        98,
        80,
        token === "ship" ? 0.04 * sway : 0,
      );
      break;
    }
    case "ship":
      sprite("cloud", -28 + 15 * sway, -56, 89, 43, 0, 0.62);
      water(24);
      sprite(
        "ship",
        -13 + 26 * u,
        2 + 6 * wave,
        151,
        114,
        0.073 * cos(2.3 * t),
      );
      water(46);
      break;
    case "wind": {
      const clear = [
        "yunus-people",
        "musa-plague-lifted",
        "hud-rescue",
      ].includes(id);
      sprite(
        id === "yunus-people"
          ? "house"
          : id === "muhammad-support"
            ? "tree"
            : "palm",
        0,
        12,
        148,
        118,
        0.025 * wave,
      );
      sprite(
        "cloud",
        clear ? -55 * ease(u) : 25 * sway,
        -37,
        115,
        70,
        0,
        clear ? 1 - ease(u * 1.5) : 0.64,
      );
      for (let j = 0; j < 3; j++) {
        const v = (t * 0.55 + j / 3) % 1;
        layer(ctx, () => {
          ctx.globalAlpha = 0.86 * sin(PI * v);
          path(
            ctx,
            Array.from({ length: 30 }, (_, i) => [
              v * 112 - 82 + i * 2,
              17 * j - 30 + 6 * sin(0.14 * i + v * 6),
            ]),
            "#f9e7b8",
            2.2,
          );
        });
      }
      breeze();
      break;
    }
    case "stones": {
      const sink = id === "musa-qarun",
        turn = id === "lut-overturn",
        veil = id === "lut-eyes";
      if (veil) {
        sprite("house", 0, 4, 130);
        for (let i = 0; i < 3; i++)
          sprite(
            "cloud",
            24 * sin(t + i),
            -16 + i * 17,
            131,
            70,
            0,
            0.44 + 0.4 * u,
          );
        break;
      }
      const fall = ease((u - 0.16) * 1.6);
      shadow(43, 83);
      layer(ctx, () => {
        ctx.beginPath();
        ctx.rect(-100, -95, 200, 136);
        ctx.clip();
        sprite(
          "house",
          0,
          6 + (sink ? 74 : turn ? 27 : 0) * fall,
          118,
          94,
          turn ? PI * fall : 0.028 * sin(t * 20) * fall,
        );
      });
      if (sink) {
        sprite("rock", -39, 40, 65, 39, -0.2);
        sprite("rock", 39, 40, 65, 39, 0.2);
      } else if (turn || id === "lut-rescue") {
        for (let i = 0; i < 10; i++) {
          const v = (t * 0.82 + i * 0.37) % 1;
          sprite(
            "stone",
            63 * sin(i * 4) - v * 13,
            124 * v - 70,
            14 + i,
            13 + i,
            t * 2 + i,
            sin(PI * v),
          );
        }
      } else {
        sprite("cloud", 10 * sway, -39, 145, 75);
        glow(0, -32, 60, 35, "#fff", Math.pow(Math.max(0, sin(t * 6)), 12));
      }
      sparks(0, 36, 62, 29, 25, "#a16c39");
      break;
    }
    case "fire":
      glow(0, 0, 84, 83, "#ff992b", 0.68 + 0.12 * wave);
      shadow(57);
      sprite("fire", 0, 4, 146, 129);
      for (let i = 0; i < 5; i++) {
        const h = 65 + 18 * cos(i * 4) + 11 * sin(8 * t + i);
        sprite(
          "flame",
          (i - 2) * 15,
          19 - h / 2,
          49,
          h,
          0.16 * sin(6 * t + i),
          0.79,
        );
      }
      sparks(0, -28, 43, 89, 24, "#f8851c");
      break;
    case "birds":
      sprite("mountain", 0, 27, 136, 78);
      for (let i = 0; i < 4; i++) {
        const a = 1.2 * t + (i * PI) / 2;
        dove(
          51 * cos(a),
          -25 + 21 * sin(a) + 5 * sin(i + t * 3),
          40 + 11 * sin(a),
          t * 13 + i,
        );
      }
      break;
    case "building":
      shadow(40);
      sprite("base", 0, 7, 166, 135);
      for (let i = 0; i < 4; i++) {
        const v = ease(u * 5 - i);
        sprite("block", -56 + 16 * i, -51 + v * (46 + 6 * i), 23, 18, 0.1, v);
      }
      break;
    case "ram":
      shadow(57);
      sprite("ram", 0, 57 - (126 + 2 * wave) * 0.45, 146, 126 + 2 * wave);
      sprite("leaf", -53 + 8 * sway, 36 + 6 * wave, 25, 25, t);
      break;
    case "scales": {
      const tilt = 0.17 * sin(3.3 * t) * Math.exp(-0.37 * t);
      shadow(54);
      const balance = () => sprite("scales", 0, 1, 144, 126);
      layer(ctx, () => {
        ctx.beginPath();
        ctx.rect(-12, -65, 24, 130);
        ctx.rect(-40, 26, 80, 40);
        ctx.clip();
        balance();
      });
      for (const side of [-1, 1]) {
        layer(ctx, () => {
          ctx.translate(0, -40);
          ctx.rotate(tilt);
          ctx.translate(0, 40);
          ctx.beginPath();
          ctx.rect(side < 0 ? -72 : 10, -58, 62, 82);
          ctx.clip();
          balance();
        });
      }
      glow(50 * cos(t * 2), -38, 10, 9, "#ffe69c", 0.8);
      break;
    }
    case "shirt":
      shadow(65, 52);
      sprite("shirt", 5 * sway, 4 * wave, 147, 134, 0.083 * sway);
      if (id === "yaqub-scent") breeze(9);
      else sparks(0, 0, 49, 110);
      break;
    case "grain":
      if (id === "musa-fruits") {
        shadow(49);
        sprite("fruit", 0, 0, 127, 113, -0.1);
        breeze(12);
      } else {
        shadow(58);
        sprite("grain", 3 * wave, 0, 142, 126, 0.052 * wave);
        if (id === "musa-years") breeze(0);
        else sparks(0, -20, 54, 76);
      }
      break;
    case "spring":
      sprite("spring", 0, 4, 153, 131);
      for (let i = 0; i < (id === "musa-water" ? 12 : 4); i++) {
        const v = (t * 1.7 + i * 0.618) % 1,
          x = 6 + 30 * v * sin(i * 7);
        path(
          ctx,
          [
            [x, -13 + v * 45],
            [x + 1, -9 + v * 45],
          ],
          "#cbffff",
          1.7,
        );
      }
      ripples(-5, 35, 37);
      break;
    case "fish":
      water(28);
      sprite(
        id === "yunus-rescue" ? "whale" : "fish",
        -16 + 32 * u,
        -10 + 13 * wave,
        150,
        135,
        -0.19 * cos(t * 2.3),
      );
      water(43);
      for (let i = 0; i < 6; i++) {
        const v = (t * 0.64 + i / 6) % 1;
        glow(-57 + 6 * sin(i + t), 13 - v * 46, 4, 4, "#49b1be", sin(v * PI));
      }
      break;
    case "plant": {
      const w = 70 + 72 * ease(u * 1.55);
      shadow(59);
      sprite("plant", 0, 57 - w * 0.4, w, w * 0.87, 0.046 * wave);
      break;
    }
    case "staff": {
      const bend = ease((t - 1.5) / 3.4),
        turn = ease((t - 0.3) / 1.6);
      shadow(45, 80);
      // One continuous tapered spine, initially straight. Scales follow the travelling bend.
      layer(ctx, () => {
        ctx.translate(0, 23 * turn);
        ctx.rotate(-0.88 * (1 - turn));
        const points = Array.from({ length: 91 }, (_, i) => {
          const v = i / 90;
          return [
            -74 + v * (151 - 36 * bend) + 8 * bend * sin(t * 2),
            bend * (19 * sin(9 * v - t * 3) - 31 * ease((v - 0.74) * 4)),
          ];
        });
        for (let i = 0; i < 90; i++) {
          const [x, y] = points[i],
            [xx, yy] = points[i + 1];
          const radius =
            4.6 + bend * (3.4 - 7 * Math.exp(-i / 12) - (2 * i) / 90);
          const g = ctx.createLinearGradient(x, y - radius, x, y + radius);
          g.addColorStop(0, "#73320d");
          g.addColorStop(0.23, "#f5bf68");
          g.addColorStop(0.6, i % 3 ? "#a35c24" : "#88451c");
          g.addColorStop(1, "#492006");
          path(
            ctx,
            [
              [x, y],
              [xx, yy],
            ],
            g,
            2 * radius,
          );
        }
        const [x, y] = points[90];
        sprite(
          "head",
          x + 14 * bend,
          y - 1,
          44 * bend,
          39 * bend,
          -0.12 + 0.13 * sin(3 * t),
          bend,
        );
      });
      break;
    }
    case "sea": {
      const split = ease((u - 0.12) * 2.1);
      layer(ctx, () => {
        ctx.globalAlpha = split;
        const sand = ctx.createLinearGradient(0, -9, 0, 65);
        sand.addColorStop(0, "#fff4db");
        sand.addColorStop(1, "#c99351");
        ctx.fillStyle = sand;
        ctx.beginPath();
        ctx.moveTo(-3, -9);
        ctx.lineTo(3, -9);
        ctx.lineTo(49, 58);
        ctx.quadraticCurveTo(0, 70, -49, 58);
        ctx.fill();
        for (let i = 0; i < 32; i++) {
          const p = (i / 32 + t * 0.17) % 1;
          const x = sin(i * 7) * p * p * 24;
          path(
            ctx,
            [
              [x, -8 + p * p * 68],
              [x + 9 * p, -9 + p * p * 68],
            ],
            "#f9db99",
            1.4,
          );
        }
      });
      for (const side of [-1, 1])
        sprite(
          "wave",
          side * (22 + 39 * split),
          12 - 13 * split + 3 * sin(t * 4 + side),
          107 - 26 * split,
          82 + 58 * split,
          0.08 * side * wave,
          1,
          side < 0,
        );
      ripples(0, 47, 56 * (1 - split));
      break;
    }
    case "rain":
      for (let i = 0; i < 39; i++) {
        const v = (i * 0.732 + t * 1.48) % 1,
          x = 59 * sin(i * 31) - v * 13,
          y = 82 * v - 28;
        path(
          ctx,
          [
            [x, y],
            [x - 2, y + 7],
          ],
          "#6194a4",
          1.2,
        );
      }
      sprite("cloud", 6 * sway, -34, 147, 86);
      water(46);
      break;
    case "locusts": {
      const small = id === "musa-qummal";
      sprite("grain", -25, 8, 97, 116, 0.09 * sway);
      for (let i = 1; i < 5; i++) {
        const v = (t * 0.29 + i / 5) % 1;
        sprite(
          small ? "beetle" : "locust",
          v * 136 - 68,
          49 * sin(i * 4 + v * 3),
          39,
          33,
          0.22 * sin(8 * t + i),
          sin(v * PI),
        );
      }
      sprite(
        small ? "beetle" : "locust",
        -14 + 48 * u,
        5 + 6 * wave,
        106,
        88,
        -0.16 + 0.05 * sin(8 * t),
      );
      break;
    }
    case "frogs":
      for (let i = 0; i < 3; i++) {
        const v = (t * 0.59 + i / 3) % 1,
          hop = Math.max(0, sin(v * tau)),
          x = i * 46 - 46 + 7 * sway,
          y = i === 1 ? 44 : 18;
        ripples(x, y, 31);
        sprite("frog", x, y - 20 - hop * 39, 63, 49 + hop * 9, -0.19 * hop);
      }
      break;
    case "red-water":
      shadow(48);
      sprite("bowl", 0, 7, 155, 127);
      ripples(0, -11, 48, "#ffc185");
      break;
    case "mountain": {
      const lift = id === "musa-mountain-raised",
        crush = id === "musa-speech-mountain",
        v = ease((u - 0.25) * 2);
      shadow(49, lift ? 72 - 23 * v : 76);
      const h = 117 - (crush ? 72 * v : 0);
      sprite(
        "mountain",
        crush ? v * sin(t * 24) * 3 : 0,
        47 - h * 0.39 - (lift ? 40 * v : 0),
        155,
        h,
      );
      if (crush)
        for (let i = 0; i < 10; i++)
          sprite(
            "stone",
            64 * sin(i * 4) * v,
            39 - 46 * sin(PI * v) * cos(i),
            18,
            15,
            i + t,
            v,
          );
      else if (!lift)
        for (let i = 0; i < 3; i++)
          dove(42 * sin(t + i * 2), -40 + 12 * cos(i + t), 32, t * 12 + i);
      else sparks(0, 32, 48, 20);
      break;
    }
    case "cloud":
      sprite("palm", 0, 21, 139, 93);
      sprite("cloud", 18 * sway, -31, 147, 82);
      sparks(0, 14, 48, 48);
      break;
    case "cradle":
      shadow(53);
      sprite("cradle", 6 * wave, 1, 149, 125, 0.105 * wave);
      if (id === "isa-cradle") sparks(0, -26, 39, 58);
      else ripples(0, 54, 65);
      break;
    case "metal": {
      shadow(53);
      sprite("iron", 0, 7, 137, 109);
      const bend = ease(u * 1.45);
      const arc = Array.from({ length: 45 }, (_, i) => [
        i * 2.6 - 57,
        -39 - 27 * bend * sin((PI * i) / 44),
      ]);
      path(ctx, arc, "#472d20", 10);
      path(ctx, arc, "#bba189", 7);
      path(
        ctx,
        arc.map(([x, y]) => [x, y - 2]),
        "#ffe0b9",
        2,
      );
      sparks(5, -24, 48, 43, 14, "#ff9520");
      break;
    }
    case "hoopoe": {
      const beat = sin(t * 12),
        x = -24 + 48 * u,
        y = 6 + 7 * sin(t * 2.4) - 3 * beat;
      const wing = (back) =>
        layer(ctx, () => {
          ctx.translate(x + (back ? 6 : -4), y + 4);
          ctx.rotate((back ? 0.4 : -0.12) * beat + 0.13 * cos(t * 12));
          ctx.scale(-1, (back ? 0.79 : 1) * beat);
          ctx.globalAlpha = back ? 0.86 : 1;
          sprite("wing", -9, -31, 75, 78, 0.12);
        });
      wing(true);
      sprite("hoopBody", x, y, 146, 130, 0.035 * wave);
      wing(false);
      break;
    }
    case "ant":
      sprite("leaf", 0, 7, 159, 125, 0.35);
      sprite(
        "ant",
        -29 + 58 * u,
        9 - 22 * u + sin(24 * t),
        98,
        82,
        -0.32 + 0.035 * sin(t * 17),
      );
      break;
    case "architecture":
      shadow(56);
      layer(ctx, () => {
        ctx.beginPath();
        ctx.rect(-90, 54 - 118 * ease(0.37 + u), 180, 125);
        ctx.clip();
        sprite("palace", 0, 0, 137, 122);
      });
      sparks(0, 50 - 100 * ease(0.37 + u), 53, 26);
      break;
    case "throne": {
      const v = ease((u - 0.15) * 2.8);
      shadow(57);
      sprite(
        "throne",
        -36 + 36 * v,
        25 - 25 * v,
        62 + 79 * v,
        57 + 72 * v,
        0,
        0.25 + 0.75 * v,
      );
      sparks(0, 3, 60, 109, 26);
      break;
    }
    case "copper":
      sprite("copper", -5, -3, 143, 129);
      glow(19, 45, 44, 20, "#ff9d1e", 0.7 + 0.18 * wave);
      ripples(19, 50, 29, "#fff5ad");
      sparks(19, 32, 29, 42, 14, "#f4801b");
      break;
    case "wood":
      shadow(47);
      sprite("log", 0, 1, 147, 119, 0.06 * ease(u));
      sprite(
        "termite",
        -42 + 78 * u,
        9 - 17 * u + sin(t * 16),
        52,
        47,
        -0.22 + 0.047 * wave,
      );
      sparks(-15 + 33 * u, 30, 17, 29, 12, "#97602b");
      break;
    case "nights":
      sprite("sky", 0, 0, 171, 147);
      sparks(0, 0, 62, 100, 28, "#fff4ca");
      for (let i = 0; i < 3; i++)
        sprite(
          "crescent",
          42 * i - 42,
          i === 1 ? -14 : 9,
          44,
          41,
          -0.18,
          0.32 + 0.68 * ease(u * 4 - i),
        );
      break;
    case "clay-bird": {
      const v = ease((u - 0.21) * 2.3);
      shadow(49, 52 - 20 * v);
      layer(ctx, () => {
        ctx.filter =
          "sepia(" + (1 - v) + ") brightness(" + (0.56 + 0.44 * v) + ")";
        if (!v) sprite("doveUp", -12, 12, 103, 89);
        else
          dove(
            -12 + 32 * v,
            12 - 36 * v,
            103 + 15 * v,
            PI / 2 + Math.max(0, t - 2) * 12,
          );
      });
      sparks(0, 24, 44, 40);
      break;
    }
    case "table":
      shadow(55);
      sprite("table", 0, 2, 147, 119);
      if (id === "isa-food") sprite("fruit", -40, 33, 44, 40, 0.07 * wave);
      else glow(0, -32, 72, 39, "#ffcc64", 0.42 + 0.1 * wave);
      sparks(0, -31, 57, 60);
      break;
    case "night-journey": {
      sprite("sanctuary", -44, 19, 70, 66);
      sprite("town", 39, 8, 99, 84);
      const arc = Array.from({ length: 45 }, (_, i) => [
        2 * i - 45,
        -17 - 34 * sin((i * PI) / 44),
      ]);
      path(ctx, arc, "#c79039", 1.5);
      const [x, y] = arc[Math.round(44 * ease(u))];
      glow(x, y, 15, 15, "#eca52c", 1);
      glow(x, y, 6, 6, "#fff", 1);
      break;
    }
    case "moon": {
      sprite("sky", 0, 0, 179, 159);
      sparks(0, 0, 68, 115, 28, "#fff");
      const gap = 18 * ease((u - 0.21) * 2.4);
      for (const side of [-1, 1])
        layer(ctx, () => {
          ctx.translate(side * gap, side * gap * 0.21);
          ctx.rotate(0.23 + side * gap * 0.004);
          ctx.beginPath();
          ctx.rect(side < 0 ? -75 : 0, -72, 75, 144);
          ctx.clip();
          sprite("moon", 0, 0, 125, 112);
        });
      break;
    }
    default:
      throw Error("Unmapped scene " + scene);
  }
}

// Dependencies for each scene include its event-specific variants.
const required = {
  book: "acf",
  light: "cdfa",
  stars: "acdf",
  ship: "a",
  wind: "acdf",
  stones: "adf",
  fire: "d",
  birds: "ab",
  building: "af",
  ram: "bd",
  scales: "a",
  shirt: "ad",
  grain: "adf",
  spring: "d",
  fish: "abf",
  plant: "b",
  staff: "c",
  sea: "ad",
  rain: "a",
  locusts: "abf",
  frogs: "b",
  "red-water": "d",
  mountain: "abd",
  cloud: "ad",
  cradle: "a",
  metal: "c",
  hoopoe: "b",
  ant: "bd",
  architecture: "c",
  throne: "a",
  copper: "c",
  wood: "c",
  nights: "cd",
  "clay-bird": "b",
  table: "cf",
  "night-journey": "d",
  moon: "cd",
};
export async function prepare(sign) {
  const keys = required[sign.scene];
  const art = Object.fromEntries(
    await Promise.all([...keys].map(async (k) => [k, await load(k)])),
  );
  return (ctx, time) => paint(ctx, art, sign, time);
}
export function createScene(canvas, sign, onFailure, initialElapsed = 0) {
  const ctx = canvas.getContext("2d");
  if (!ctx) {
    onFailure();
    return;
  }
  canvas.dataset.renderer = "illustrated";
  const metrics = renderMetrics(canvas);
  let elapsed = initialElapsed,
    playing = false,
    reduced = false,
    frame,
    last,
    draw,
    disposed = false;
  function render() {
    if (!draw || !canvas.width) return;
    const started = performance.now();
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    layer(ctx, () => {
      ctx.translate(canvas.width / 2, canvas.height / 2);
      const s = Math.min(canvas.width / 210, canvas.height / 194);
      ctx.scale(s, s);
      ctx.imageSmoothingQuality = "high";
      draw(ctx, reduced ? sign.durationSeconds * 0.72 : elapsed);
    });
    canvas.dataset.sceneTime = elapsed.toFixed(2);
    metrics.drawn(started);
  }
  function tick(now) {
    if (disposed) return;
    metrics.frame(now);
    if (last) elapsed += Math.min(now - last, 100) / 1000;
    last = now;
    if (elapsed > sign.durationSeconds + 1.1) elapsed %= sign.durationSeconds;
    render();
    frame = requestAnimationFrame(tick);
  }
  function setPlaying(active, still = false) {
    if (disposed) return;
    metrics.resetFrameClock();
    cancelAnimationFrame(frame);
    last = 0;
    playing = active && !still;
    reduced = still;
    canvas.dataset.animationActive = String(playing);
    render();
    if (draw && playing) frame = requestAnimationFrame(tick);
  }
  const observer = new ResizeObserver(([entry]) => {
    canvas.width = Math.round(entry.contentRect.width * 2);
    canvas.height = Math.round(entry.contentRect.height * 2);
    render();
  });
  observer.observe(canvas);
  prepare(sign)
    .then((fn) => {
      if (disposed) return;
      draw = fn;
      setPlaying(playing, reduced);
    })
    .catch(() => {
      if (!disposed) onFailure();
    });
  return {
    setPlaying,
    getElapsed: () => elapsed,
    dispose() {
      disposed = true;
      canvas.dataset.animationActive = "false";
      cancelAnimationFrame(frame);
      observer.disconnect();
    },
  };
}
