const v = require("vscode");
const assert = require("node:assert");
const path = require("node:path");

exports.run = async () => {
  const root = path.resolve(__dirname,"..");
  const open = name => v.workspace.openTextDocument(path.join(root,"examples",name+".meow"));
  const doc = await open("count");
  await v.window.showTextDocument(doc);
  assert.equal(doc.languageId,"meowpp");
  await v.extensions.getExtension("meowplusplus.meowplusplus").activate();
  const list = await v.commands.executeCommand("vscode.executeCompletionItemProvider",doc.uri,new v.Position(0,0));
  assert(list.items.some(i=>i.label==="小猫整数"));
  const hover = await v.commands.executeCommand("vscode.executeHoverProvider",doc.uri,new v.Position(0,1));
  assert(hover.length);
  const finished = new Promise((resolve,reject)=>{
    const timer=setTimeout(()=>reject(Error("No task result")),20000);
    const sub=v.tasks.onDidEndTaskProcess(event=>{
      if (event.execution.task.source!=="Meow++") return;
      clearTimeout(timer);
      sub.dispose();
      resolve(event.exitCode);
    });
  });
  await v.commands.executeCommand("meowpp.run");
  assert.equal(await finished,0);
  const bad = await open("broken_missing_semicolon");
  await v.window.showTextDocument(bad);
  for (let n=0;n<100;n++) {
    if (v.languages.getDiagnostics(bad.uri).some(d=>d.code==="E1007")) {
      console.log("MPP_EDITOR_PASS");
      return;
    }
    await new Promise(resolve=>setTimeout(resolve,100));
  }
  throw Error("Missing E1007");
};
