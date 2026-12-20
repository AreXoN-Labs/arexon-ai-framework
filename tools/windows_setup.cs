using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.IO.Compression;
using System.Reflection;
using System.Security.AccessControl;
using System.Security.Cryptography;
using System.Security.Principal;
using System.Text;
using System.Text.RegularExpressions;
using System.Threading.Tasks;
using System.Windows.Forms;

internal static class WindowsSetup
{
    private const string Title = "AreXoN Lite Setup";
    private const string ArchiveRoot = "AreXoN Lite Windows amd64/";
    private const int MaxSize = 128 * 1024 * 1024;

    [STAThread]
    private static int Main(string[] args)
    {
        if (args.Length == 1 && args[0] == "--self-check")
        {
            try { using (var payload = OpenVerifiedPayload()) CheckInventory(payload); return 0; }
            catch { return 2; }
        }
        if (args.Length != 0) return 2;

        Application.EnableVisualStyles();
        using (var window = new Form { Text = Title, Width = 460, Height = 210, StartPosition = FormStartPosition.CenterScreen })
        {
            var stack = new FlowLayoutPanel { Dock = DockStyle.Fill, Padding = new Padding(12) };
            var status = new Label { Text = "Choose a setup operation.", Width = 390, Height = 30 };
            stack.Controls.Add(status);
            window.Controls.Add(stack);
            string[] actions = { "Install", "Update", "Rollback" };
            bool working = false;
            foreach (string action in actions)
            {
                string selected = action;
                var button = new Button { Text = selected, Width = 105, Height = 34 };
                stack.Controls.Add(button);
                button.Click += async (sender, eventArgs) =>
                {
                    if (working) return;
                    working = true;
                    status.Text = selected + " in progress…";
                    try
                    {
                        string result = await Task.Run(() => Run(selected));
                        status.Text = selected + " finished.";
                        MessageBox.Show(window, result, Title, MessageBoxButtons.OK, MessageBoxIcon.Information);
                    }
                    catch (Exception error)
                    {
                        status.Text = selected + " stopped.";
                        MessageBox.Show(window, error.Message, Title, MessageBoxButtons.OK, MessageBoxIcon.Error);
                    }
                    finally { working = false; }
                };
            }
            window.FormClosing += (sender, eventArgs) => { if (working) eventArgs.Cancel = true; };
            Application.Run(window);
        }
        return 0;
    }

    private static MemoryStream OpenVerifiedPayload()
    {
        var assembly = Assembly.GetExecutingAssembly();
        using (var expected = new StreamReader(assembly.GetManifestResourceStream("setup.sha256")))
        using (var source = assembly.GetManifestResourceStream("setup.zip"))
        using (var sha = SHA256.Create())
        {
            if (source.Length <= 0 || source.Length > MaxSize) throw new InvalidDataException("Invalid package size.");
            var bytes = new MemoryStream((int)source.Length);
            source.CopyTo(bytes);
            bytes.Position = 0;
            string actual = BitConverter.ToString(sha.ComputeHash(bytes)).Replace("-", "").ToLowerInvariant();
            if (!String.Equals(expected.ReadToEnd().Trim(), actual, StringComparison.Ordinal))
            {
                bytes.Dispose();
                throw new InvalidDataException("The installer payload does not match its embedded checksum.");
            }
            bytes.Position = 0;
            return bytes;
        }
    }

    private static string SafeName(ZipArchiveEntry entry)
    {
        if (!entry.FullName.StartsWith(ArchiveRoot, StringComparison.Ordinal))
            throw new InvalidDataException("Unexpected file in installer.");
        string name = entry.FullName.Substring(ArchiveRoot.Length);
        if (!Regex.IsMatch(name, @"\A[A-Za-z0-9._+/-]{1,240}\z") || entry.Length > 16 * 1024 * 1024)
            throw new InvalidDataException("Unsafe installer member.");
        foreach (string part in name.Split('/'))
            if (part.Length == 0 || part == "." || part == ".." || part.EndsWith(".", StringComparison.Ordinal) ||
                Regex.IsMatch(part, @"\A(CON|PRN|AUX|NUL|COM[0-9]|LPT[0-9])(\.|\z)", RegexOptions.IgnoreCase))
                throw new InvalidDataException("Unsupported installer path component.");
        return name;
    }

    private static void CheckInventory(Stream payload)
    {
        using (var archive = new ZipArchive(payload, ZipArchiveMode.Read, true))
        {
            long length = 0;
            var names = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
            foreach (var entry in archive.Entries)
            {
                if (!names.Add(SafeName(entry)) || names.Count > 128 || (length += entry.Length) > MaxSize)
                    throw new InvalidDataException("Unsafe installer inventory.");
            }
            if (!names.Contains("Setup.ps1") || !names.Contains("bundle.json"))
                throw new InvalidDataException("Missing installer entry point.");
        }
        payload.Position = 0;
    }

    private static string Run(string action)
    {
        using (var payload = OpenVerifiedPayload())
        {
            CheckInventory(payload);
            string temp = Path.GetFullPath(Path.GetTempPath());
            var drive = new DriveInfo(Path.GetPathRoot(temp));
            if (drive.DriveType != DriveType.Fixed || drive.DriveFormat != "NTFS" ||
                drive.AvailableFreeSpace < 30L * 1024 * 1024 * 1024 + 2L * MaxSize)
                throw new IOException("Setup needs a local NTFS temporary folder that leaves 30 GiB free.");
            for (var folder = new DirectoryInfo(temp); folder != null; folder = folder.Parent)
                if ((folder.Attributes & FileAttributes.ReparsePoint) != 0)
                    throw new IOException("The temporary path contains a reparse point.");
            string root = Path.Combine(temp, "AreXoN-Lite-" + Guid.NewGuid().ToString("N"));
            if (Directory.Exists(root) || File.Exists(root))
                throw new IOException("The private setup destination already exists.");
            var acl = new DirectorySecurity();
            var sid = WindowsIdentity.GetCurrent().User;
            acl.SetOwner(sid);
            acl.SetAccessRuleProtection(true, false);
            acl.AddAccessRule(new FileSystemAccessRule(sid, FileSystemRights.FullControl,
                InheritanceFlags.ContainerInherit | InheritanceFlags.ObjectInherit, PropagationFlags.None,
                AccessControlType.Allow));
            Directory.CreateDirectory(root, acl);
            var created = new List<string>();
            var directories = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
            try
            {
                using (var archive = new ZipArchive(payload, ZipArchiveMode.Read))
                {
                    foreach (var entry in archive.Entries)
                    {
                        string file = Path.Combine(root, SafeName(entry).Replace('/', Path.DirectorySeparatorChar));
                        string folder = Path.GetDirectoryName(file);
                        for (string parent = folder; parent != root; parent = Path.GetDirectoryName(parent))
                            directories.Add(parent);
                        Directory.CreateDirectory(folder);
                        using (var output = new FileStream(file, FileMode.CreateNew, FileAccess.Write, FileShare.None))
                        {
                            created.Add(file);
                            using (var input = entry.Open()) input.CopyTo(output);
                        }
                    }
                }
                string powershell = Path.Combine(Environment.SystemDirectory, @"WindowsPowerShell\v1.0\powershell.exe");
                string script = Path.Combine(root, "Setup.ps1");
                var start = new ProcessStartInfo(powershell, "-NoProfile -NonInteractive -File \"" + script + "\" -Action " + action)
                {
                    WorkingDirectory = root, UseShellExecute = false, CreateNoWindow = true,
                    RedirectStandardOutput = true, RedirectStandardError = true
                };
                using (var process = Process.Start(start))
                {
                    var errors = process.StandardError.ReadToEndAsync();
                    string output = process.StandardOutput.ReadToEnd();
                    process.WaitForExit();
                    if (process.ExitCode != 0) throw new InvalidOperationException(errors.Result.Trim());
                    return String.IsNullOrWhiteSpace(output) ? "Setup finished." : output.Trim();
                }
            }
            finally
            {
                foreach (string file in created) TryDelete(file, false);
                var ordered = new List<string>(directories);
                ordered.Sort((a, b) => b.Length.CompareTo(a.Length));
                foreach (string folder in ordered) TryDelete(folder, true);
                TryDelete(root, true);
            }
        }
    }

    private static void TryDelete(string path, bool directory)
    {
        try
        {
            if ((File.GetAttributes(path) & FileAttributes.ReparsePoint) != 0) return;
            if (directory) Directory.Delete(path, false);
            else File.Delete(path);
        }
        catch (IOException) { }
        catch (UnauthorizedAccessException) { }
    }
}
