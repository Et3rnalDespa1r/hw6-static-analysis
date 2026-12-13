import os
import shutil
import socket
import time
from pathlib import Path
from subprocess import PIPE, STDOUT, Popen, TimeoutExpired
from uuid import uuid4

import pytest

from ru.hse.client.Client import Client


def _wait_server(process: Popen, log_path: Path, url: str) -> None:
    deadline = time.monotonic() + 12
    while process.poll() is None and time.monotonic() < deadline:
        if "Enter stop to stop a server:" in log_path.read_text(errors="replace"):
            return
        time.sleep(0.1)
    log = log_path.read_text(errors="replace")
    raise RuntimeError(f"Server did not start at {url}\n{log}")


def _stop_server(process: Popen) -> None:
    if process.poll() is not None:
        return
    try:
        process.communicate("stop\n", timeout=5)
    except TimeoutExpired:
        process.terminate()
        try:
            process.wait(timeout=3)
        except TimeoutExpired:
            process.kill()
            process.wait()


class TestServerClientSystem:
    @pytest.fixture(scope="module")
    def server_url(self, tmp_path_factory):
        external_url = os.getenv("SERVER_URL")
        if external_url:
            yield external_url
            return

        host = "127.0.0.1"
        with socket.socket() as port_selector:
            port_selector.bind((host, 0))
            port = port_selector.getsockname()[1]

        project_root = Path(__file__).resolve().parents[4]
        jar = project_root / "server" / "HomeTask04Java.jar"
        java = shutil.which("java")
        if java is None:
            pytest.fail("Java is required for the system tests.")

        url = f"http://{host}:{port}"
        server_workdir = tmp_path_factory.mktemp("java-server")
        log_path = server_workdir / "server.log"
        with log_path.open("wb") as server_log:
            process = Popen(
                [str(Path(java).resolve()), "-jar", str(jar), str(port)],
                cwd=server_workdir,
                stdin=PIPE,
                stdout=server_log,
                stderr=STDOUT,
                text=True,
            )
            try:
                _wait_server(process, log_path, url)
                yield url
            finally:
                _stop_server(process)

    def test_client_register_success(self, server_url):
        client = Client(server_url, None)
        login = f"register_{uuid4().hex}"
        account = client.register(login, "somePassword")
        assert account is not None
        assert account.active_session is not None
        client.logout(account)

    def test_client_login_success(self, server_url):
        client = Client(server_url, None)
        login = f"relogin_{uuid4().hex}"
        account = client.register(login, "somePassword")
        client.logout(account)

        account = client.login(login, "somePassword")
        assert account is not None
        assert account.active_session is not None
        client.logout(account)
