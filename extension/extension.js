const vscode = require('vscode');
const path = require('node:path');
const {promisify} = require('node:util');
const execFile = promisify(require('node:child_process').execFile);

exports.activate = context => {
  const diagnostics = vscode.languages.createDiagnosticCollection('DocTrail');
  context.subscriptions.push(diagnostics, vscode.commands.registerCommand('doctrail.scan', async () => {
    const folders = vscode.workspace.workspaceFolders;
    if (!folders?.length) return vscode.window.showWarningMessage('Open a local folder first.');
    const folder = folders.length === 1 ? folders[0] : await vscode.window.showWorkspaceFolderPick();
    if (!folder || folder.uri.scheme !== 'file' || !vscode.workspace.isTrusted) return;
    const python = vscode.workspace.getConfiguration('doctrail').get('python') ||
      (process.platform === 'win32' ? 'python' : 'python3');
    const root = folder.uri.fsPath;
    await vscode.window.withProgress({location:vscode.ProgressLocation.Notification, title:'DocTrail: checking saved Markdown files'}, async () => {
      try {
        const args = ['-I','-X','utf8',context.asAbsolutePath('check.pyz'),'--json',root];
        const opts = {cwd:context.extensionPath,windowsHide:true,maxBuffer:16000000};
        const {stdout} = await execFile(python,args,opts).catch(error => {
          if (error.code === 1 && error.stdout) return error;
          throw error;
        });
        const result = JSON.parse(stdout);
        const groups = new Map();
        diagnostics.clear();
        for (const i of result.issues) {
          const line = Math.max(0,i.line-1);
          const msg = i.code + ': ' + i.target + (i.hint ? ' — try ' + i.hint : '');
          const d = new vscode.Diagnostic(new vscode.Range(line,0,line,1),msg,vscode.DiagnosticSeverity.Warning);
          d.source = 'DocTrail';
          if (!groups.has(i.file)) groups.set(i.file,[]);
          groups.get(i.file).push(d);
        }
        for (const [file,items] of groups) diagnostics.set(vscode.Uri.file(path.join(root,file)),items);
        if (groups.size) await vscode.commands.executeCommand('workbench.actions.view.problems');
        vscode.window.showInformationMessage('DocTrail: '+result.files+' files, '+result.links+' local links, '+result.issues.length+' findings.');
      } catch (e) {
        vscode.window.showErrorMessage('DocTrail: check Python 3.12+ and doctrail.python. '+String(e.message).slice(0,300));
      }
    });
  }));
};
