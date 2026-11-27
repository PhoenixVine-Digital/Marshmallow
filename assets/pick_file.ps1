# Shows the file window of Windows (the one File Explorer and other programs use: Open or Save) and writes the path chosen into the file `out`.
# Marshmallow runs this; arguments: open or save, the title, the folder to start in, the file filter, the name to start with, the file to write. "(none)" stands for none.
param([string]$mode, [string]$title, [string]$dir, [string]$filter, [string]$name, [string]$out)
# say the window knows about screen scaling (else Windows draws it small and stretches it, which blurs it): per-monitor aware v2, or the older system-wide one
Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
public static class Dpi {
    [DllImport("user32.dll")] public static extern bool SetProcessDpiAwarenessContext(IntPtr value);
    [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
    public static void Enable() {
        try { if (SetProcessDpiAwarenessContext(new IntPtr(-4))) return; } catch (Exception) { }
        try { SetProcessDPIAware(); } catch (Exception) { }
    }
}
"@
[Dpi]::Enable()
Add-Type -AssemblyName System.Windows.Forms
[System.Windows.Forms.Application]::EnableVisualStyles()
# an owner that stays on top of other windows, so the window comes to the front
$owner = New-Object System.Windows.Forms.Form
$owner.TopMost = $true
if ($mode -eq 'save') {
    $d = New-Object System.Windows.Forms.SaveFileDialog
    $d.OverwritePrompt = $true
} elseif ($mode -eq 'folder') {
    # (a folder is chosen with the same window as a file, which Windows 10 and 11 show in the modern style: the name box is left as it is, and the folder it is in is the answer)
    $d = New-Object System.Windows.Forms.OpenFileDialog
    $d.ValidateNames = $false
    $d.CheckFileExists = $false
    $d.CheckPathExists = $true
    $d.FileName = 'Select this folder'
} else {
    $d = New-Object System.Windows.Forms.OpenFileDialog
}
$d.Title = $title
if ($dir -ne '(none)') { $d.InitialDirectory = $dir }
$d.Filter = $filter
if ($name -ne '(none)') { $d.FileName = $name }
$d.RestoreDirectory = $true
$result = $d.ShowDialog($owner)
if ($result -eq [System.Windows.Forms.DialogResult]::OK) {
    if ($mode -eq 'folder') {
        [System.IO.File]::WriteAllText($out, [System.IO.Path]::GetDirectoryName($d.FileName))
    } else {
        [System.IO.File]::WriteAllText($out, $d.FileName)
    }
}
$owner.Dispose()
