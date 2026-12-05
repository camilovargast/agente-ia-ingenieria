import json
import subprocess
import sys
import time
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen


def check(url, process=None):
    for _ in range(60):
        if process and process.poll() is not None:
            raise SystemExit("La aplicación terminó antes de responder.")
        try:
            with urlopen(url + "/api/health", timeout=1) as response:
                assert json.load(response)["status"] == "ok"
        except URLError:
            time.sleep(0.25)
            continue
        break
    else:
        raise SystemExit("La aplicación no respondió al chequeo de arranque.")
    with urlopen(url, timeout=3) as response:
        assert "Asistente de ingeniería" in response.read().decode()
    with urlopen(url + "/api/projects/invernadero/trace", timeout=3) as response:
        assert json.load(response)["complete"]["percent"] == 75
    with urlopen(url + "/api/config", timeout=3) as response:
        assert isinstance(json.load(response)["copilot"], bool)
    print(f"Arranque y datos de demo verificados en {url}")


if __name__ == "__main__":
    if len(sys.argv) == 2:
        check(sys.argv[1])
    else:
        executable, port = sys.argv[1:]
        launcher = Path(executable).resolve()
        process = subprocess.Popen([launcher, "servir", "--port", port], cwd=launcher.parents[2])
        try:
            check(f"http://127.0.0.1:{port}", process)
        finally:
            process.terminate()
            process.wait(timeout=10)
