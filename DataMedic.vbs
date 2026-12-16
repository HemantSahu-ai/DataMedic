' Double-click to start DataMedic with no black window.
Set shell = CreateObject("WScript.Shell")
Set fso = CreateObject("Scripting.FileSystemObject")
shell.CurrentDirectory = fso.GetParentFolderName(WScript.ScriptFullName)
shell.Run """.venv\Scripts\pythonw.exe"" launcher.pyw", 0, False
