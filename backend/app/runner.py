from pathlib import Path
import subprocess
import tempfile
import time
import uuid

TIMEOUT_SECONDS = 3
MEMORY = "128m"
CPUS = "0.5"

def _run(cmd: list[str], cwd: Path, timeout: int = TIMEOUT_SECONDS):
    start = time.perf_counter()
    try:
        completed = subprocess.run(
            cmd,
            cwd=cwd,
            text=True,
            capture_output=True,
            timeout=timeout,
        )
        elapsed = int((time.perf_counter() - start) * 1000)
        return completed, elapsed
    except subprocess.TimeoutExpired:
        return None, int((time.perf_counter() - start) * 1000)

def run_submission(language: str, source: str, input_data: str, expected: str):
    language = language.lower()
    if language not in {"python", "cpp"}:
        return "UNSUPPORTED_LANGUAGE", 0

    with tempfile.TemporaryDirectory(prefix=f"judge-{uuid.uuid4().hex}-") as td:
        work = Path(td)
        if language == "python":
            source_file = work / "main.py"
            source_file.write_text(source, encoding="utf-8")
            image = "python:3.12-slim"
            run_cmd = [
                "docker", "run", "--rm",
                "--network", "none",
                "--memory", MEMORY,
                "--cpus", CPUS,
                "--pids-limit", "64",
                "--read-only",
                "--tmpfs", "/tmp:rw,noexec,nosuid,size=32m",
                "-i",
                "-v", f"{work}:/app:ro",
                "-w", "/app",
                image,
                "python", "main.py",
            ]
        else:
            source_file = work / "main.cpp"
            source_file.write_text(source, encoding="utf-8")
            image = "gcc:14"
            run_cmd = [
                "docker", "run", "--rm",
                "--network", "none",
                "--memory", MEMORY,
                "--cpus", CPUS,
                "--pids-limit", "64",
                "-v", f"{work}:/app",
                "-w", "/app",
                image,
                "sh", "-lc",
                "g++ -std=c++17 -O2 main.cpp -o main && ./main",
            ]

        try:
            start = time.perf_counter()
            proc = subprocess.Popen(
                run_cmd,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )
            try:
                stdout, stderr = proc.communicate(input=input_data, timeout=TIMEOUT_SECONDS)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.communicate()
                return "TIME_LIMIT_EXCEEDED", int((time.perf_counter() - start) * 1000)

            elapsed = int((time.perf_counter() - start) * 1000)
        except (FileNotFoundError, OSError):
            return "RUNNER_UNAVAILABLE", 0

        if proc.returncode != 0:
            return "RUNTIME_ERROR", elapsed

        actual = stdout.strip()
        if actual == expected.strip():
            return "ACCEPTED", elapsed
        return "WRONG_ANSWER", elapsed
