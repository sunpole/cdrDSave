// cdrDSave.exe — tiny WinExe launcher.
// Default: starts gui\cdrdsave_gui.pyw via pythonw.exe (no console window).
// --update / update: opens the updater dialog (src\cdrdsave_update.py --gui).
// --version, --help: show a small message box.
// The script is intentionally dependency-free (.NET Framework 4.x, C# 5).

using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Windows.Forms;
using Microsoft.Win32;

namespace CdrDSaveLauncher
{
    internal static class Program
    {
        [STAThread]
        private static int Main(string[] args)
        {
            Application.EnableVisualStyles();
            string root = AppDomain.CurrentDomain.BaseDirectory.TrimEnd('\\');
            string first = args.Length > 0 ? args[0].Trim() : "";
            string lower = first.ToLowerInvariant();

            if (lower == "--version" || lower == "-v" || lower == "version")
            {
                MessageBox.Show("cdrDSave " + ReadVersion(root), "cdrDSave",
                    MessageBoxButtons.OK, MessageBoxIcon.Information);
                return 0;
            }
            if (lower == "--help" || lower == "-h" || lower == "help")
            {
                MessageBox.Show(
                    "cdrDSave " + ReadVersion(root) + "\r\n\r\n" +
                    "Double-click: open cdrDSave.\r\n" +
                    "cdrDSave.exe --update: check and install updates from GitHub / npm.\r\n" +
                    "Terminal: use 'cdrdsave' (npm install -g cdrdsave) or\r\n" +
                    "  python src\\cdrdsave.py <file.cdr> <version> [-o <out.cdr>].\r\n\r\n" +
                    "Requires Windows, Python 3.10+ (Tkinter) and CorelDRAW 2024 (v25).",
                    "cdrDSave launcher", MessageBoxButtons.OK, MessageBoxIcon.Information);
                return 0;
            }

            bool update = lower == "--update" || lower == "update";
            string script = Path.Combine(root, update ? @"src\cdrdsave_update.py" : @"gui\cdrdsave_gui.pyw");
            if (!File.Exists(script))
            {
                MessageBox.Show(
                    "Required file was not found:\r\n" + script +
                    "\r\n\r\nRun cdrDSave.exe from the project root (next to src\\ and gui\\).",
                    "cdrDSave", MessageBoxButtons.OK, MessageBoxIcon.Error);
                return 2;
            }

            string prefix;
            string pythonw = FindPythonw(root, out prefix);
            if (pythonw == null)
            {
                MessageBox.Show(
                    "pythonw.exe was not found.\r\n\r\n" +
                    "Install Python 3.10+ with Tkinter and enable 'Add python.exe to PATH', " +
                    "or set the CDRDSAVE_PYTHONW environment variable to the full path of pythonw.exe.",
                    "cdrDSave", MessageBoxButtons.OK, MessageBoxIcon.Error);
                return 2;
            }

            string arguments = prefix + "\"" + script + "\"" + (update ? " --gui" : "");
            try
            {
                ProcessStartInfo info = new ProcessStartInfo();
                info.FileName = pythonw;
                info.Arguments = arguments;
                info.WorkingDirectory = root;
                info.UseShellExecute = false;
                info.CreateNoWindow = true;
                Process.Start(info);
                return 0;
            }
            catch (Exception ex)
            {
                MessageBox.Show(
                    "Failed to start cdrDSave:\r\n" + ex.Message,
                    "cdrDSave", MessageBoxButtons.OK, MessageBoxIcon.Error);
                return 1;
            }
        }

        private static string ReadVersion(string root)
        {
            try
            {
                string path = Path.Combine(root, "VERSION.txt");
                if (File.Exists(path))
                {
                    string value = File.ReadAllText(path).Trim();
                    if (value.Length > 0) return value;
                }
            }
            catch
            {
            }
            return "0.0.0";
        }

        private static string FindPythonw(string root, out string prefix)
        {
            prefix = "";
            string env = Environment.GetEnvironmentVariable("CDRDSAVE_PYTHONW");
            if (!string.IsNullOrEmpty(env) && File.Exists(env)) return env;

            string[] local =
            {
                Path.Combine(root, @".venv\Scripts\pythonw.exe"),
                Path.Combine(root, @"venv\Scripts\pythonw.exe"),
                Path.Combine(root, "pythonw.exe")
            };
            foreach (string candidate in local)
            {
                if (File.Exists(candidate)) return candidate;
            }

            string pathVar = Environment.GetEnvironmentVariable("PATH") ?? "";
            foreach (string rawDir in pathVar.Split(';'))
            {
                string dir = rawDir.Trim().Trim('"');
                if (dir.Length == 0) continue;
                try
                {
                    string candidate = Path.Combine(dir, "pythonw.exe");
                    if (File.Exists(candidate)) return candidate;
                }
                catch
                {
                }
            }

            // Python Launcher fallback: pyw.exe -3.
            foreach (string rawDir in pathVar.Split(';'))
            {
                string dir = rawDir.Trim().Trim('"');
                if (dir.Length == 0) continue;
                try
                {
                    string candidate = Path.Combine(dir, "pyw.exe");
                    if (File.Exists(candidate))
                    {
                        prefix = "-3 ";
                        return candidate;
                    }
                }
                catch
                {
                }
            }

            // Registry fallback for python.org installs (highest PythonCore version first).
            foreach (RegistryKey hive in new[] { Registry.CurrentUser, Registry.LocalMachine })
            {
                try
                {
                    using (RegistryKey core = hive.OpenSubKey(@"SOFTWARE\Python\PythonCore"))
                    {
                        if (core == null) continue;
                        List<string> names = new List<string>(core.GetSubKeyNames());
                        names.Sort();
                        names.Reverse();
                        foreach (string name in names)
                        {
                            using (RegistryKey install = core.OpenSubKey(name + @"\InstallPath"))
                            {
                                if (install == null) continue;
                                string dir = install.GetValue("ExecutablePath") as string;
                                if (!string.IsNullOrEmpty(dir))
                                {
                                    string candidate = dir;
                                    if (!candidate.EndsWith("pythonw.exe", StringComparison.OrdinalIgnoreCase))
                                    {
                                        string folder = Path.GetDirectoryName(dir);
                                        candidate = folder == null ? null : Path.Combine(folder, "pythonw.exe");
                                    }
                                    if (candidate != null && File.Exists(candidate)) return candidate;
                                }
                                string installDir = install.GetValue("") as string;
                                if (!string.IsNullOrEmpty(installDir))
                                {
                                    string candidate = Path.Combine(installDir, "pythonw.exe");
                                    if (File.Exists(candidate)) return candidate;
                                }
                            }
                        }
                    }
                }
                catch
                {
                }
            }
            return null;
        }
    }
}
