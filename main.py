import os
import shlex
import shutil
import subprocess
import platform
from pathlib import Path
import psutil
import re

class PyTerm:
    def __init__(self):   # ✅ double underscores here
        self.cwd = Path.cwd().resolve()
        self.history = []

    def _print(self, msg=""):
        print(msg)

    def execute_line(self, line: str) -> int:
        line = line.strip()
        if not line:
            return 0
        self.history.append(line)

        try:
            parts = shlex.split(line, posix=not platform.system().lower().startswith("win"))
            cmd, args = parts[0], parts[1:]
        except Exception:
            self._print("Invalid command format")
            return 1

        if cmd == "pwd":
            self._print(self.cwd)
        elif cmd == "ls":
            target = self.cwd if not args else (self.cwd / args[0])
            if not target.exists():
                self._print(f"ls: path not found: {target}")
            elif target.is_file():
                self._print(target.name)
            else:
                for p in sorted(target.iterdir(), key=lambda x: (not x.is_dir(), x.name.lower())):
                    self._print(p.name + ("/" if p.is_dir() else ""))
        elif cmd == "cd":
            if not args:
                self._print("cd: missing path")
            else:
                new = (self.cwd / args[0]).resolve()
                if new.is_dir():
                    self.cwd = new
                else:
                    self._print(f"cd: not a directory: {new}")
        elif cmd == "mkdir":
            if not args:
                self._print("mkdir: missing name")
            else:
                (self.cwd / args[0]).mkdir(parents=True, exist_ok=True)
        elif cmd == "rm":
            if not args:
                self._print("rm: missing target")
            else:
                target = self.cwd / args[0]
                if target.is_dir():
                    shutil.rmtree(target, ignore_errors=True)
                elif target.exists():
                    target.unlink()
                else:
                    self._print(f"rm: no such file or directory: {target}")
        elif cmd == "touch":
            if not args:
                self._print("touch: missing filename")
            else:
                (self.cwd / args[0]).touch(exist_ok=True)
        elif cmd == "cat":
            if not args:
                self._print("cat: missing filename")
            else:
                try:
                    self._print((self.cwd / args[0]).read_text(encoding="utf-8"))
                except Exception as e:
                    self._print(f"cat error: {e}")
        elif cmd == "cpu":
            self._print(f"CPU usage: {psutil.cpu_percent(interval=0.2)}%")
        elif cmd == "mem":
            mem = psutil.virtual_memory()
            self._print(
                f"Memory: {mem.percent}% used "
                f"({round(mem.used/1e9,2)} GB of {round(mem.total/1e9,2)} GB)"
            )
        elif cmd == "ps":
            self._print(f"{'PID':>6}  {'CPU%':>5}  {'MEM%':>5}  NAME")
            for p in psutil.process_iter(attrs=["pid", "name", "cpu_percent", "memory_percent"]):
                info = p.info
                self._print(
                    f"{info['pid']:>6}  {info['cpu_percent']:5.1f}  "
                    f"{info['memory_percent']:5.1f}  {info['name']}"
                )
        elif cmd == "history":
            for i, h in enumerate(self.history, 1):
                self._print(f"{i}: {h}")
        elif cmd == "help":
            self._print(
                "Built-ins: pwd, ls, cd, mkdir, rm, touch, cat, cpu, mem, ps, history, help, exit, nl"
            )
        elif cmd == "exit":
            raise SystemExit
        elif cmd == "nl":
            if not args:
                self._print("usage: nl \"your instruction here\"")
            else:
                text = " ".join(args).lower()
                cmds = self.parse_nl(text)
                for c in cmds:
                    self._print(f"# Interpreted: {c}")
                    self.execute_line(c)
        else:
            try:
                proc = subprocess.run(parts, cwd=str(self.cwd), capture_output=True, text=True)
                if proc.stdout:
                    self._print(proc.stdout.strip())
                if proc.stderr:
                    self._print(proc.stderr.strip())
            except Exception as e:
                self._print(f"Error running command: {e}")
        return 0

    def parse_nl(self, text: str):
        cmds = []
        m = re.search(r"(create|make).*folder.*called\s+([a-zA-Z0-9_\-\.]+)", text)
        if m: cmds.append(f"mkdir {m.group(2)}")
        m = re.search(r"move\s+([^\s]+)\s+(to|into)\s+([^\s]+)", text)
        if m: cmds.append(f"mv {m.group(1)} {m.group(3)}")
        if "list files" in text or "show files" in text: cmds.append("ls")
        m = re.search(r"(delete|remove)\s+([^\s]+)", text)
        if m: cmds.append(f"rm {m.group(2)}")
        if "cpu" in text: cmds.append("cpu")
        if "memory" in text or "ram" in text: cmds.append("mem")
        if not cmds: cmds.append(text)
        return cmds

    def run_demo(self):
        demo_cmds = [
            "pwd",
            "ls",
            "mkdir hack_test",
            "cd hack_test",
            "touch hello.txt",
            "ls",
            "cpu",
            "mem",
            "nl \"create a folder called demo\"",
            "nl \"move hello.txt into demo\"",
            "nl \"show files\""
        ]
        for cmd in demo_cmds:
            print(f"\n>>> {cmd}")
            self.execute_line(cmd)


if __name__ == "__main__":
    term = PyTerm()
    term.run_demo()
    
