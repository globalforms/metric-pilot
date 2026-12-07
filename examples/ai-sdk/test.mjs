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
