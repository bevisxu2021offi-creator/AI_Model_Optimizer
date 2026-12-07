const assert = require("node:assert/strict");
const vscode = require("vscode");
const fs = require("node:fs");
const path = require("node:path");

async function run() {
  const extension = vscode.extensions.getExtension("ai-optimizer-local.ai-optimizer-local");
  assert.ok(extension, "Development extension should be present");
  await extension.activate();
  const commands = await vscode.commands.getCommands(true);
  assert.ok(commands.includes("aiOptimizer.open"));
  assert.ok(commands.includes("aiOptimizer.recommend"));
  assert.ok(commands.includes("aiOptimizer.exportUsage"));
  fs.writeFileSync(path.join(__dirname, "qa-result.txt"), "Activated and verified all three commands.\n");
}

module.exports = {run};
