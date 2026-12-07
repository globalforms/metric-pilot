import { generateText, jsonSchema, Output } from "ai";
import { createHash, randomUUID } from "node:crypto";
import { mkdir, readFile, rename, writeFile } from "node:fs/promises";
import { spawnSync } from "node:child_process";
import { join } from "node:path";
import { fileURLToPath } from "node:url";

function contract(command, value) {
  const script = fileURLToPath(new URL("./contract.py", import.meta.url));
  const result = spawnSync(process.env.PYTHON || "python3", [script, command], {
    input: JSON.stringify(value), encoding: "utf8", maxBuffer: 32 * 1024 * 1024,
  });
  if (result.error) throw result.error;
  if (result.status !== 0) throw new Error(result.stderr);
  return JSON.parse(result.stdout);
}

// model is an AI SDK LanguageModel instance or a Gateway model string.
// cacheNamespace identifies the endpoint/deployment and any caller-side settings.
export async function predictFormSpec({ model, pdf, cacheDir, cacheNamespace }) {
  if (!cacheNamespace || !cacheDir) throw new Error("Supply cacheNamespace and cacheDir");
  const { schema, prompt } = contract("export");
  const system = prompt + "\nReturn the bare spec. Use one-based pages and top-left PDF points [x, y, width, height].";
  const identity = typeof model === "string" ? ["gateway", model] : [model.provider, model.modelId];
  const key = createHash("sha256").update(JSON.stringify([cacheNamespace, identity, system, schema]))
    .update(pdf).digest("hex");
  await mkdir(cacheDir, { recursive: true, mode: 0o700 });
  const path = join(cacheDir, key + ".json");
  try {
    return contract("validate", JSON.parse(await readFile(path, "utf8")));
  } catch (error) {
    if (error.code !== "ENOENT") throw error;
  }

  const { output } = await generateText({
    model, system, maxRetries: 0,
    output: Output.object({ schema: jsonSchema(schema) }),
    messages: [{ role: "user", content: [{ type: "file", data: pdf, mediaType: "application/pdf" }] }],
  });
  const spec = contract("validate", output);
  const temporary = path + "." + randomUUID();
  await writeFile(temporary, JSON.stringify(spec), { mode: 0o600 });
  await rename(temporary, path);
  return spec;
}
