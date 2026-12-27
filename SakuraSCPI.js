var shell = new ActiveXObject("WScript.Shell");

var macroPath = Editor.ExpandParameter("$M");
var pos = macroPath.lastIndexOf("\\");
var pyPath = macroPath.substring(0, pos + 1) + "main.py";

Editor.SelectAll();
Editor.Copy();

var cmd = 'python "' + pyPath + '"';
shell.Run(cmd, 1, true);