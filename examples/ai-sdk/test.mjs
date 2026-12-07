import assert from "node:assert/strict";
import { test } from "node:test";
import { mkdtemp, readFile, rm } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { MockLanguageModelV3 } from "ai/test";
import { predictFormSpec } from "./predict.mjs";

test("validate a fixture, replay it, and reject a dangling reference", async () => {
  const fixture = new URL("../../fixtures/locker/", import.meta.url);
  const pdf = await readFile(new URL("locker.pdf", fixture));
  const reference = JSON.parse(await readFile(new URL("reference.json", fixture), "utf8"));
  const cacheDir = await mkdtemp(join(tmpdir(), "metric-pilot-sdk-"));
  const model = new MockLanguageModelV3({
    doGenerate: async () => ({
      content: [{ type: "text", text: JSON.stringify(reference) }],
      finishReason: { unified: "stop", raw: "stop" },
      usage: { inputTokens: {}, outputTokens: {} }, warnings: [],
    }),
  });
  try {
    const input = { model, pdf, cacheDir, cacheNamespace: "fixture" };
    assert.deepEqual(await predictFormSpec(input), reference);
    assert.deepEqual(await predictFormSpec(input), reference);
    assert.equal(model.doGenerateCalls.length, 1);
    Object.values(reference.fields)[0].regions = ["absent"];
    await assert.rejects(predictFormSpec({ ...input, cacheNamespace: "invalid" }), /Unknown or multiply owned region/);
  } finally {
    await rm(cacheDir, { recursive: true, force: true });
  }
});

test("Track B uses the supplied spec and scenario, and replays identical requests", async () => {
  const { predictCompletion } = await import("./predict.mjs");
  const fixture = new URL("../../fixtures/locker/", import.meta.url);
  const load = async path => JSON.parse(await readFile(new URL(path, fixture), "utf8"));
  const scenario = await readFile(new URL("scenarios/collection.txt", fixture), "utf8");
  const cacheDir = await mkdtemp(join(tmpdir(), "metric-pilot-b-"));
  const model = new MockLanguageModelV3({
    doGenerate: async ({ prompt }) => {
      const { spec } = JSON.parse(prompt.at(-1).content[0].text);
      const id = "slot" in spec.fields ? "slot" : "locker";
      return { content: [{ type: "text", text: JSON.stringify({ [id]: { value: "B-14" } }) }],
        finishReason: { unified: "stop", raw: "stop" }, usage: { inputTokens: {}, outputTokens: {} }, warnings: [] };
    },
  });
  try {
    const input = { model, scenario, spec: await load("reference.json"), cacheDir, cacheNamespace: "mock" };
    assert.deepEqual(await predictCompletion(input), { locker: { value: "B-14" } });
    await predictCompletion(input);
    assert.equal(model.doGenerateCalls.length, 1);
    assert.deepEqual(await predictCompletion({ ...input, spec: await load("predictions/receipt.json") }),
      { slot: { value: "B-14" } });
    await predictCompletion({ ...input, scenario: scenario + " Additional case facts." });
    assert.equal(model.doGenerateCalls.length, 3);
  } finally {
    await rm(cacheDir, { recursive: true, force: true });
  }
});
