import assert from "node:assert/strict";
import test, { after } from "node:test";
import { readFile } from "node:fs/promises";
import { prepare, createScene } from "../src/scenes/illustrations.js";
import { createScene as createCamel } from "../src/scenes/camelWalk.js";

const content = JSON.parse(
  await readFile(
    new URL("../src/content/journey.json", import.meta.url),
    "utf8",
  ),
);
const events = new Map(
  content.profiles.flatMap((p) => p.signs.map((s) => [s.id, s])),
);
const originals = Object.fromEntries(
  [
    "Image",
    "ResizeObserver",
    "requestAnimationFrame",
    "cancelAnimationFrame",
  ].map((k) => [k, globalThis[k]]),
);
const loads = new Set(),
  frames = new Map();
let frameId = 0;
class LocalImage {
  set src(value) {
    this.url = value;
    this.loaded = this.read();
    loads.add(this.loaded);
    this.loaded.finally(() => loads.delete(this.loaded));
    this.loaded.then(
      () => this.onload?.(),
      () => this.onerror?.(),
    );
  }
  async read() {
    const bytes = await readFile(
      new URL("../public" + this.url, import.meta.url),
    );
    assert.equal(bytes.subarray(0, 4).toString(), "RIFF", this.url);
    assert.equal(bytes.subarray(8, 12).toString(), "WEBP", this.url);
  }
  decode() {
    return this.loaded;
  }
}
globalThis.Image = LocalImage;
let connectedObservers = 0;
globalThis.ResizeObserver = class {
  constructor(callback) {
    this.callback = callback;
    this.connected = false;
  }
  observe() {
    this.connected = true;
    connectedObservers++;
    this.callback([{ contentRect: { width: 210, height: 194 } }]);
  }
  disconnect() {
    if (this.connected) connectedObservers--;
    this.connected = false;
  }
};
globalThis.requestAnimationFrame = (callback) => {
  frames.set(++frameId, callback);
  return frameId;
};
globalThis.cancelAnimationFrame = (id) => frames.delete(id);
after(() => {
  for (const [key, value] of Object.entries(originals)) {
    if (value === undefined) delete globalThis[key];
    else globalThis[key] = value;
  }
});

function context() {
  const commands = [],
    stack = [];
  const ctx = { globalAlpha: 1, commands };
  for (const name of "beginPath clearRect clip closePath ellipse fill fillRect lineTo moveTo quadraticCurveTo rect rotate scale stroke transform translate".split(
    " ",
  )) {
    ctx[name] = (...args) => {
      assert.ok(
        args.every(Number.isFinite),
        `${name}: invalid numeric coordinate`,
      );
      commands.push([name, ...args]);
    };
  }
  ctx.save = () => stack.push(ctx.globalAlpha);
  ctx.restore = () => {
    assert.ok(stack.length);
    ctx.globalAlpha = stack.pop();
  };
  ctx.drawImage = (image, ...args) => {
    assert.ok(
      image instanceof LocalImage,
      "Missing event artwork/sheet dependency",
    );
    assert.ok(args.every(Number.isFinite));
    commands.push(["image", image.url, ...args]);
  };
  for (const name of ["createRadialGradient", "createLinearGradient"])
    ctx[name] = (...args) => {
      assert.ok(args.every(Number.isFinite));
      return {
        addColorStop: (offset, color) => {
          assert.ok(offset >= 0 && offset <= 1);
          assert.equal(typeof color, "string");
        },
      };
    };
  return ctx;
}
async function settle() {
  await Promise.all([...loads]);
  await new Promise((resolve) => setImmediate(resolve));
}
function step(now) {
  const jobs = [...frames.values()];
  frames.clear();
  jobs.forEach((fn) => fn(now));
}

test("current illustrated renderer draws all 81 non-camel events with valid local assets and finite coordinates at three poses", async () => {
  assert.equal(events.size, 82);
  for (const sign of events.values()) {
    if (sign.scene === "camel") continue;
    const draw = await prepare(sign);
    for (const time of [
      0,
      sign.durationSeconds * 0.45,
      sign.durationSeconds * 0.85,
    ]) {
      const ctx = context();
      draw(ctx, time);
      assert.ok(ctx.commands.length > 0, sign.id);
    }
  }
});
test("the current staff, hoopoe and fire have distinct early and late drawing commands", async () => {
  for (const id of ["musa-staff", "sulayman-hoopoe", "ibrahim-fire"]) {
    const draw = await prepare(events.get(id)),
      early = context(),
      late = context();
    draw(early, 0.2);
    draw(late, 5.5);
    assert.notDeepEqual(early.commands, late.commands, id);
  }
});
for (const [id, create] of [
  ["ibrahim-fire", createScene],
  ["salih-camel", createCamel],
]) {
  test(`${id}: renderer resumes, freezes, reduces motion and cancels frames/observers on disposal`, async () => {
    const ctx = context(),
      canvas = { dataset: {}, width: 0, height: 0, getContext: () => ctx };
    let failed = false;
    const controller = create(canvas, events.get(id), () => {
      failed = true;
    });
    controller.setPlaying(true);
    await settle();
    assert.equal(failed, false);
    assert.equal(canvas.dataset.animationActive, "true");
    assert.equal(frames.size, 1);
    step(1000);
    step(1120);
    assert.ok(controller.getElapsed() > 0);
    const time = controller.getElapsed();
    controller.setPlaying(false);
    assert.equal(frames.size, 0);
    assert.equal(controller.getElapsed(), time);
    controller.setPlaying(true, true);
    assert.equal(frames.size, 0);
    assert.equal(canvas.dataset.animationActive, "false");
    controller.setPlaying(true);
    assert.equal(frames.size, 1);
    controller.dispose();
    assert.equal(frames.size, 0);
    assert.equal(connectedObservers, 0);
    assert.equal(canvas.dataset.animationActive, "false");
    controller.setPlaying(true);
    assert.equal(frames.size, 0, "Disposed renderer must not restart");
  });
}
test("specified durations and shared-event actor notes remain intact", () => {
  for (const sign of events.values())
    assert.ok(sign.durationSeconds >= 3 && sign.durationSeconds <= 9);
  assert.equal(events.get("musa-staff").durationSeconds, 9);
  assert.equal(events.get("sulayman-hoopoe").durationSeconds, 7);
  const shirt = (id) =>
    content.profiles
      .find((p) => p.id === id)
      .signs.find((s) => s.id === "yusuf-shirt-sight");
  assert.notEqual(shirt("yusuf").note, shirt("yaqub").note);
  assert.deepEqual(shirt("yusuf").verses, shirt("yaqub").verses);
});
