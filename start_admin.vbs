Set objShell = CreateObject("WScript.Shell")
Set objFSO = CreateObject("Scripting.FileSystemObject")

' Get the directory where this script is located
strScriptPath = objFSO.GetParentFolderName(WScript.ScriptFullName)
strPythonScript = strScriptPath & "\screenshot_tool_silent.pyw"

' Run pythonw.exe (Python without console window) with admin rights
Set objShellApp = CreateObject("Shell.Application")
objShellApp.ShellExecute "pythonw.exe", """" & strPythonScript & """", strScriptPath, "runas", 0
