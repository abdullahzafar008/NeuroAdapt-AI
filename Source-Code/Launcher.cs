using System;
using System.IO;
using System.IO.Compression;
using System.Diagnostics;
using System.Reflection;
using System.Windows.Forms;
using Microsoft.Win32;
[assembly: AssemblyTitle("NeuroAdapt AI")]
[assembly: AssemblyVersion("0.2.0.0")]
class Launcher {
    static string programs = Environment.GetFolderPath(Environment.SpecialFolder.Programs);
    static string desktop = Environment.GetFolderPath(Environment.SpecialFolder.DesktopDirectory);
    static string root = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),"Programs","NeuroAdapt AI");
    const string key = @"Software\Microsoft\Windows\CurrentVersion\Uninstall\NeuroAdaptAI";
    static void Shortcut(string dir,string exe){
        dynamic shell=Activator.CreateInstance(Type.GetTypeFromProgID("WScript.Shell"));
        if(File.Exists(Path.Combine(dir,"NeuroAdapt AI.lnk")))return;
        dynamic link=shell.CreateShortcut(Path.Combine(dir,"NeuroAdapt AI.lnk"));
        link.TargetPath=exe;link.WorkingDirectory=Path.GetDirectoryName(exe);link.Save();
    }
    static bool Ask(string text){return MessageBox.Show(text,"NeuroAdapt AI",MessageBoxButtons.YesNo)==DialogResult.Yes;}
    [STAThread] static int Main(string[] args){
        try{
#if REMOVE
            if(!Ask("Remove application files? Local profiles will remain."))return 0;
            foreach(string rel in File.ReadAllLines(Path.Combine(root,"manifest.txt"))){
                string path=Path.GetFullPath(Path.Combine(root,rel));
                if(!path.StartsWith(root+Path.DirectorySeparatorChar,StringComparison.OrdinalIgnoreCase))throw new IOException("Invalid path.");
                File.Delete(path);
            }
            foreach(string dir in new[]{desktop,programs}){
                string link=Path.Combine(dir,"NeuroAdapt AI.lnk");
                if(!File.Exists(link))continue;
                dynamic shell=Activator.CreateInstance(Type.GetTypeFromProgID("WScript.Shell"));
                if(String.Equals(shell.CreateShortcut(link).TargetPath,Path.Combine(root,"NeuroAdapt.exe"),StringComparison.OrdinalIgnoreCase))File.Delete(link);
            }
            Registry.CurrentUser.DeleteSubKey(key,false);
            MessageBox.Show("Application removed. The uninstaller and empty folders may remain.");return 0;
#else
            bool smoke=args.Length==1 && args[0]=="--smoke";
            string temp=Path.GetTempPath();
            if(temp.Length>90 && AppDomain.CurrentDomain.BaseDirectory.Length<90)
                temp=AppDomain.CurrentDomain.BaseDirectory;
            string dir=Path.Combine(temp,Path.GetRandomFileName());
            if(Directory.Exists(dir))throw new IOException("Temporary directory collision. Try again.");
#if INSTALL
            if(!smoke){
                if(!Ask("Install NeuroAdapt AI for this account and create a Start menu shortcut?"))return 0;
                dir=root;
                if(Directory.Exists(root) && File.Exists(Path.Combine(root,"NeuroAdapt.exe")))throw new IOException("Uninstall the existing version first.");
            }
#endif
            Directory.CreateDirectory(dir);
            if(dir==root && File.Exists(Path.Combine(root,"Remove.exe"))){
                string manifest=Path.Combine(root,"manifest.txt");
                if(!File.Exists(manifest)||Array.IndexOf(File.ReadAllLines(manifest),"Remove.exe")<0)
                    throw new IOException("The installation directory contains unrelated files.");
                File.Delete(Path.Combine(root,"Remove.exe"));
            }
            using(Stream s=Assembly.GetExecutingAssembly().GetManifestResourceStream("bundle"))
            using(var zip=new ZipArchive(s,ZipArchiveMode.Read)){
                zip.ExtractToDirectory(dir);
#if INSTALL
                using(var f=new StreamWriter(Path.Combine(dir,"manifest.txt")))
                    foreach(var item in zip.Entries)if(item.Name!="")f.WriteLine(item.FullName);
#endif
            }
            string exe=Path.Combine(dir,"NeuroAdapt.exe");
#if INSTALL
            if(!smoke){
                using(var k=Registry.CurrentUser.CreateSubKey(key)){
                    k.SetValue("DisplayName","NeuroAdapt AI");k.SetValue("DisplayVersion","0.2");
                    k.SetValue("UninstallString","\""+Path.Combine(dir,"Remove.exe")+"\"");
                }
                Shortcut(programs,exe);
                if(Ask("Add a desktop shortcut too?"))Shortcut(desktop,exe);
                MessageBox.Show("Installed. Open NeuroAdapt AI from Start.");return 0;
            }
#endif
            var launch = new ProcessStartInfo(exe,smoke?"--smoke":"");
            launch.UseShellExecute=false;
            launch.EnvironmentVariables["TEMP"]=dir;
            launch.EnvironmentVariables["TMP"]=dir;
            var p=Process.Start(launch);p.WaitForExit();
            Directory.Delete(dir,true);return p.ExitCode;
#endif
        }catch(Exception e){if(args.Length==0)MessageBox.Show(e.Message,"NeuroAdapt AI");else Console.Error.WriteLine(e.ToString());return 1;}
    }
}
