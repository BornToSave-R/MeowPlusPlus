const v = require("vscode");
const {execFile} = require("child_process");
const {existsSync} = require("fs");
const path = require("path");
const tokens = require("./TOKENS.json");

function python() {
  const configured = v.workspace.getConfiguration("meowpp").get("python");
  if (configured) return [configured];
  if (process.platform !== "win32") return ["python3"];
  const uv = path.join(require("os").homedir(), ".local", "bin", "uv.exe");
  return existsSync(uv) ? [uv,"run","--no-project","--offline","--no-cache","python"] : ["py","-3"];
}

exports.activate = context => {
  const selector = {language:"meowpp", scheme:"file"};
  const issues = v.languages.createDiagnosticCollection("meowpp");
  const timers = new Map();
  const jobs = new Map();
  let warned = false;
  function cancel(doc) {
    clearTimeout(timers.get(doc));
    timers.delete(doc);
    const job = jobs.get(doc);
    jobs.delete(doc);
    if (job) job.kill();
  }
  function schedule(doc) {
    if (!v.languages.match(selector,doc)) return;
    cancel(doc);
    timers.set(doc,setTimeout(() => {
      timers.delete(doc);
      const [exe,...args] = python();
      const job = execFile(exe,[...args,"-E","-s",path.join(__dirname,"check.py")],
        {cwd:__dirname,timeout:10000,windowsHide:true},(error,out) => {
          if (jobs.get(doc)!==job || doc.isClosed) return;
          jobs.delete(doc);
          issues.delete(doc.uri);
          if (error) {
            if (!warned) v.window.showWarningMessage("Meow++ 检查失败，请检查 meowpp.python 设置。"+error.message);
            warned=true;
            return;
          }
          const item=JSON.parse(out);
          if (!item) return;
          const [code,msg,line,col,word]=item;
          const row=Math.min(doc.lineCount-1,line-1);
          const text=doc.lineAt(row).text;
          const start=Array.from(text).slice(0,col-1).join("").length;
          const end=Math.min(text.length,start+Math.max(1,word.length));
          const d=new v.Diagnostic(new v.Range(row,start,row,end),msg,v.DiagnosticSeverity.Error);
          d.source="Meow++"; d.code=code;
          issues.set(doc.uri,[d]);
        });
      jobs.set(doc,job);
      job.stdin.on("error",()=>{});
      job.stdin.end(doc.getText());
    },350));
  }

  context.subscriptions.push(issues,
    {dispose(){ for (const doc of [...timers.keys(),...jobs.keys()]) cancel(doc); }},
    v.workspace.onDidOpenTextDocument(schedule),
    v.workspace.onDidChangeTextDocument(e=>schedule(e.document)),
    v.workspace.onDidCloseTextDocument(doc=>{cancel(doc);issues.delete(doc.uri);}),
    v.languages.registerCompletionItemProvider(selector,{
      provideCompletionItems(){
        const items=tokens.filter(t=>!t.legacy).map(t=>{
          const c=new v.CompletionItem(t.spelling,v.CompletionItemKind.Keyword);
          c.detail=t.cpp+" · "+t.category;
          return c;
        });
        const main=new v.CompletionItem("main",v.CompletionItemKind.Snippet);
        main.insertText=new v.SnippetString("小猫整数 main() 喵\n\t$0\n\t返回 0 嗷\n呜");
        return [...items,main];
      }
    }),
    v.languages.registerHoverProvider(selector,{
      provideHover(doc,pos){
        const range=doc.getWordRangeAtPosition(pos);
        if (!range) return;
        const word=doc.getText(range);
        const t=tokens.find(t=>t.spelling===word || (t.reserved_prefix && word.startsWith(t.spelling)));
        if (t) return new v.Hover(new v.MarkdownString().appendText(t.spelling+" → "+t.cpp+(t.legacy?"（兼容写法）":"")),range);
      }
    }),
    v.commands.registerCommand("meowpp.run",async()=>{
      const doc=v.window.activeTextEditor?.document;
      if (!doc || !v.languages.match(selector,doc) || !v.workspace.isTrusted)
        return v.window.showInformationMessage("请在受信任的工作区打开 .meow 文件。");
      if (doc.isDirty && !await doc.save()) return;
      const [exe,...args]=python();
      const root=v.workspace.getWorkspaceFolder(doc.uri);
      const execution=new v.ProcessExecution(exe,[...args,"-E","-s",path.join(__dirname,"tools","run_meow.py"),doc.fileName],
        {cwd:root?.uri.fsPath || path.dirname(doc.fileName)});
      await v.tasks.executeTask(new v.Task({type:"meowpp"},root||v.TaskScope.Global,"运行 Meow++","Meow++",execution));
    }));
  v.workspace.textDocuments.forEach(schedule);
};
