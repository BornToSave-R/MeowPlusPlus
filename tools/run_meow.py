"""Build and run a saved Meow++ file in a UTF-8 console."""
from pathlib import Path
import os
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def run(src):
    if src.suffix.lower() != ".meow" or not src.is_file():
        print("请先打开并保存 .meow 文件，例如 examples/hello.meow。", file=sys.stderr)
        return 2
    compiler = ROOT / ".toolchain/bin/clang++.exe"
    if not compiler.is_file():
        compiler = Path.cwd() / ".toolchain/bin/clang++.exe"
    command = [sys.executable, str(ROOT / "meowc.py"), str(src)]
    if os.name == "nt" and compiler.is_file():
        command.extend(["--compiler", str(compiler), "--static"])
    with tempfile.TemporaryDirectory(prefix="mpp-") as folder:
        exe = Path(folder) / ("cat.exe" if os.name == "nt" else "cat")
        result = subprocess.run([*command, "-o", str(exe)])
        if result.returncode:
            return result.returncode
        return subprocess.run([str(exe)], cwd=src.parent).returncode


if __name__ == "__main__":
    if os.name == "nt":
        import ctypes
        console = ctypes.windll.kernel32
        old_input, old_output = console.GetConsoleCP(), console.GetConsoleOutputCP()
        if old_output:
            console.SetConsoleOutputCP(65001)
        if old_input:
            console.SetConsoleCP(65001)
    try:
        sys.stderr.reconfigure(encoding="utf-8")
        raise SystemExit(run(Path(sys.argv[1]).resolve()))
    finally:
        if os.name == "nt":
            if old_input:
                console.SetConsoleCP(old_input)
            if old_output:
                console.SetConsoleOutputCP(old_output)
