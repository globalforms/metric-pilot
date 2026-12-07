import { readFile } from "node:fs/promises";
import { predictCompletion } from "./predict.mjs";

const [model, specPath, scenarioPath, cacheDir] = process.argv.slice(2);
if (!model || !specPath || !scenarioPath || !cacheDir) {
  throw new Error("Usage: node complete.mjs <gateway-model> <spec.json> <scenario.txt> <private-cache-dir>");
}
const completion = await predictCompletion({
  model, spec: JSON.parse(await readFile(specPath, "utf8")),
  scenario: await readFile(scenarioPath, "utf8"), cacheDir, cacheNamespace: "gateway-defaults",
});
console.log(JSON.stringify(completion, null, 2));
