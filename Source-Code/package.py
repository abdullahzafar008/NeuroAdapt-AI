"""Create the two local Windows launchers from PyInstaller output."""

import os
import subprocess
import sys
import zipfile
from pathlib import Path

dist = Path(sys.argv[1] if len(sys.argv) > 1 else "dist") / "NeuroAdapt"
Path("Windows-Application").mkdir(exist_ok=True)
Path("build").mkdir(exist_ok=True)
csc = Path(os.environ["WINDIR"]) / "Microsoft.NET/Framework64/v4.0.30319/csc.exe"


def compile_exe(output, *options):
    subprocess.run(
        [
            str(csc),
            "/nologo",
            "/target:winexe",
            r"/win32icon:Source-Code\logo.ico",
            "/reference:System.IO.Compression.dll",
            "/reference:System.IO.Compression.FileSystem.dll",
            "/reference:Microsoft.CSharp.dll",
            *[s.replace("build/", "build\\") for s in options],
            "/out:" + str(Path(output)),
            r"Source-Code\Launcher.cs",
        ],
        check=True,
    )


compile_exe(dist / "Remove.exe", "/define:REMOVE")
with zipfile.ZipFile("build/app.zip", "w", zipfile.ZIP_DEFLATED, compresslevel=3) as z:
    for f in dist.rglob("*"):
        if f.is_file():
            z.write(f, f.relative_to(dist))
for k in ["Setup", "Portable"]:
    compile_exe(
        "Windows-Application/NeuroAdapt-AI-" + k + ".exe",
        "/define:" + ("INSTALL" if k == "Setup" else "PORTABLE"),
        "/resource:build/app.zip,bundle",
    )
