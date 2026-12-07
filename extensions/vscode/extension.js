const vscode = require("vscode");
const {randomUUID} = require("node:crypto");

function activate(context) {
  context.subscriptions.push(vscode.commands.registerCommand("aiOptimizer.open", () => {
    const port = vscode.workspace.getConfiguration("aiOptimizer").get("port", 8512);
    return vscode.env.openExternal(vscode.Uri.parse(`http://127.0.0.1:${port}`));
  }));
  context.subscriptions.push(vscode.commands.registerCommand("aiOptimizer.recommend", async () => {
    const editor = vscode.window.activeTextEditor;
    const selected = editor?.document.getText(editor.selection);
    if (selected) {
      const choice = await vscode.window.showQuickPick(["Open Recommend", "Copy selection and open Recommend"],
        {placeHolder:"Copy only the text you want to use as a prompt"});
      if (!choice) return;
      if (choice.startsWith("Copy")) await vscode.env.clipboard.writeText(selected);
    }
    await vscode.commands.executeCommand("aiOptimizer.open");
  }));
  context.subscriptions.push(vscode.commands.registerCommand("aiOptimizer.exportUsage", async () => {
    const model = await vscode.window.showInputBox({prompt:"Exact model ID, if visible", placeHolder:"Leave blank if unknown"});
    if (model === undefined) return;
    const category = await vscode.window.showQuickPick(["code","math","knowledge","reasoning","general"], {
      placeHolder:"Task category"
    });
    if (!category) return;
    const destination = await vscode.window.showSaveDialog({filters:{JSON:["json"]},
      title:"Save metadata to import in AI Optimizer History"});
    if (!destination) return;
    const event = {source_event_id:randomUUID(), timestamp:new Date().toISOString(),
      environment:"VS Code (manual)", task_category:category};
    if (model.trim()) event.model_id = model.trim();
    await vscode.workspace.fs.writeFile(destination, Buffer.from(JSON.stringify([event],null,2)));
  }));
}

module.exports = {activate};
