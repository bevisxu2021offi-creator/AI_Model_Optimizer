// Runs the extension's own classify.js on texts from stdin (JSON array) and prints the results as JSON.
const path = require("path");
const root = path.resolve(__dirname, "../../extensions/chrome");
require(path.join(root, "shared_data.js"));
require(path.join(root, "classify.js"));
let input = "";
process.stdin.on("data", chunk => input += chunk);
process.stdin.on("end", () => {
  const {classifyRules, estimateTokens, tokenMethod} = globalThis.optimizerClassify;
  const texts = JSON.parse(input);
  process.stdout.write(JSON.stringify({method: tokenMethod, results: texts.map(text =>
    ({category: classifyRules(text), tokens: estimateTokens(text)}))}));
});
