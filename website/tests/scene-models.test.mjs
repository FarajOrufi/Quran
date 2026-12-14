import assert from "node:assert/strict";
import test from "node:test";
import { readFile } from "node:fs/promises";
import { buildModel } from "../src/scenes/models.js";

const content = JSON.parse(
  await readFile(
    new URL("../src/content/journey.json", import.meta.url),
    "utf8",
  ),
);
const events = new Map(
  content.profiles.flatMap((p) => p.signs.map((s) => [s.id, s])),
);
function signature(model, time) {
  model.update(time);
  model.root.updateMatrixWorld(true);
  const state = [];
  model.root.traverse((o) => {
    if (o.isMesh)
      state.push(...o.matrixWorld.elements, ...o.material.color.toArray());
  });
  return state;
}
function release(model) {
  const geometry = new Set(),
    materials = new Set();
  model.root.traverse((o) => {
    if (o.geometry) geometry.add(o.geometry);
    if (o.material) materials.add(o.material);
  });
  geometry.forEach((g) => g.dispose());
  materials.forEach((m) => m.dispose());
}

test("all 82 sourced events have a finite renderable 3D object throughout their scene", () => {
  assert.equal(events.size, 82);
  for (const sign of events.values()) {
    const model = buildModel(sign.scene, sign.id);
    for (const time of [0, 2.5, sign.durationSeconds - 0.2]) {
      const state = signature(model, time);
      assert.ok(state.length > 16, sign.id);
      assert.ok(
        state.every(Number.isFinite),
        `${sign.id}: non-finite scene transform`,
      );
    }
    release(model);
  }
});
test("staff changes shape and color; hoopoe wings and fire geometry move", () => {
  for (const id of ["musa-staff", "sulayman-hoopoe", "ibrahim-fire"]) {
    const sign = events.get(id),
      model = buildModel(sign.scene, id);
    assert.notDeepEqual(signature(model, 0), signature(model, 5.5), id);
    release(model);
  }
});
test("scene durations stay within the approved range and the two specified examples retain their timings", () => {
  for (const s of events.values())
    assert.ok(s.durationSeconds >= 3 && s.durationSeconds <= 9, s.id);
  assert.equal(events.get("musa-staff").durationSeconds, 9);
  assert.equal(events.get("sulayman-hoopoe").durationSeconds, 7);
});
test("genealogy distinguishes siblings and general ancestry from direct parenthood", () => {
  const find = (a, b) =>
    content.tree.relations.find((r) => r.from === a && r.to === b);
  assert.equal(find("musa", "harun").displayDirectParent, false);
  assert.equal(find("ibrahim", "yusuf").displayDirectParent, false);
  assert.equal(find("ishaq", "yaqub").displayDirectParent, true);
  assert.ok(
    find("ishaq", "yaqub").islamicSupplement.url.includes("bukhari:3382"),
  );
  assert.equal(content.tradition, "islam");
});
