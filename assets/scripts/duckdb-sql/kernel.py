"""Runs the {sql} cells of an article in the real DuckDB command-line client.

An article uses it when its front matter has `jupyter: duckdb-sql`. Each article
gets one client session, so tables and settings carry over from cell to cell. End
each cell with a semicolon. A cell that fails stops the render unless its first
line is `--| error: true`.

Install it into the active venv (again after changing this file or the venv):

    jupyter kernelspec install --sys-prefix --replace assets/scripts/duckdb-sql
"""
import os
import re
import subprocess
import tempfile
import threading
import uuid

from ipykernel.kernelapp import IPKernelApp
from ipykernel.kernelbase import Kernel

ANSI = re.compile(r"\x1b\[[0-9;]*m")
TIMEOUT = 60  # seconds per cell
# Keeps results short enough for the page. A cell can change it: `.maxrows 20`
SETUP = b".maxrows 10\n.maxwidth 110\n"


class DuckDBKernel(Kernel):
    implementation = "duckdb-sql"
    implementation_version = "1.0"
    language_info = {
        "name": "sql",
        "mimetype": "application/sql",
        "file_extension": ".sql",
    }
    banner = "DuckDB SQL"
    proc = None

    def start_client(self):
        self.err = tempfile.TemporaryFile()
        self.proc = subprocess.Popen(
            ["duckdb", "-no-init", "-batch"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=self.err,
            env={**os.environ, "DUCKDB_AGENT_MODE": "0"},
        )
        self.proc.stdin.write(SETUP)

    def run(self, code):
        if self.proc is None or self.proc.poll() is not None:
            self.start_client()
        err_start = os.fstat(self.err.fileno()).st_size
        marker = f"__end_{uuid.uuid4().hex}__"
        self.proc.stdin.write(f"{code}\n.print {marker}\n".encode())
        self.proc.stdin.flush()

        timer = threading.Timer(TIMEOUT, self.proc.kill)
        timer.start()
        lines, finished = [], False
        for raw in self.proc.stdout:
            line = ANSI.sub("", raw.decode())
            if line.strip() == marker:
                finished = True
                break
            lines.append(line)
        timer.cancel()

        size = os.fstat(self.err.fileno()).st_size
        error = os.pread(self.err.fileno(), size - err_start, err_start).decode()
        if not finished:
            error += "\nThe DuckDB client stopped or timed out (unclosed quote?)."
        return "".join(lines), ANSI.sub("", error).strip()

    def do_execute(self, code, silent, store_history=True,
                   user_expressions=None, allow_stdin=False, **kwargs):
        code = "\n".join(
            l for l in code.splitlines() if not l.startswith("--|")
        ).strip()
        out, error = "", ""
        if code:
            last = code.splitlines()[-1].split("--")[0].strip()
            if last.endswith(";") or last.startswith("."):
                out, error = self.run(code)
            else:
                error = "Cell must end with a semicolon or a dot command."
        if out and not silent:
            self.send_response(self.iopub_socket, "stream",
                               {"name": "stdout", "text": out})
        if error:
            # Quarto prints "ename: evalue", which rebuilds DuckDB's own message.
            name, _, detail = error.partition(": ")
            content = {"ename": name, "evalue": detail, "traceback": []}
            self.send_response(self.iopub_socket, "error", content)
            return {"status": "error", "execution_count": self.execution_count,
                    **content}
        return {"status": "ok", "execution_count": self.execution_count,
                "payload": [], "user_expressions": {}}

    def do_shutdown(self, restart):
        if self.proc and self.proc.poll() is None:
            self.proc.stdin.close()
            self.proc.wait(timeout=10)
        self.proc = None
        return {"status": "ok", "restart": restart}


if __name__ == "__main__":
    IPKernelApp.launch_instance(kernel_class=DuckDBKernel)
