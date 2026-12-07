import { readFile } from "node:fs/promises";
import { predictFormSpec } from "./predict.mjs";

const [model, pdfPath, cacheDir] = process.argv.slice(2);
if (!model || !pdfPath || !cacheDir) {
  throw new Error("Usage: node run.mjs <gateway-provider/model> <pdf> <private-cache-dir>");
}
const spec = await predictFormSpec({
  model, pdf: await readFile(pdfPath), cacheDir, cacheNamespace: "gateway-defaults",
});
console.log(JSON.stringify(spec, null, 2));
