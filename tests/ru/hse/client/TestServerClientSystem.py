import os
import threading
import time
import pytest
from queue import Empty, Queue
from subprocess import Popen, PIPE
from pathlib import Path
from random import randint

from ru.hse.client.Client import Client

_READY_MARKER = "Server is running on http://localhost:"


def _pump(stream, sink: Queue) -> None:
    if stream is None:
        return
    for line in stream:
        sink.put(line)


def _drain(source: Queue, dest: list) -> None:
    while True:
        try:
            dest.append(source.get_nowait())
        except Empty:
            return


def _wait_routes(process: Popen, timeout_s: float = 12.0) -> None:
    stdout_lines: Queue = Queue()
    stderr_lines: Queue = Queue()
    threading.Thread(
        target=_pump, args=(process.stdout, stdout_lines), daemon=True
    ).start()
    threading.Thread(
        target=_pump, args=(process.stderr, stderr_lines), daemon=True
    ).start()

    deadline = time.time() + timeout_s
    captured_out = []
    captured_err = []
    while time.time() < deadline:
        if process.poll() is not None:
            _drain(stdout_lines, captured_out)
            _drain(stderr_lines, captured_err)
            raise RuntimeError(
                "Server exited before it was ready.\n"
                f"stdout:\n{''.join(captured_out)}\n"
                f"stderr:\n{''.join(captured_err)}"
            )
        try:
            line = stdout_lines.get(timeout=0.2)
        except Empty:
            continue
        captured_out.append(line)
        if _READY_MARKER in line:
            return

    _drain(stderr_lines, captured_err)
    raise RuntimeError(
        f"Server did not report readiness within {timeout_s}s.\n"
        f"stdout:\n{''.join(captured_out)}\n"
        f"stderr:\n{''.join(captured_err)}"
    )


class TestServerClientSystem:
    @pytest.fixture(scope="module", autouse=True)
    def server_for_tests(self):
        server_url = os.getenv("SERVER_URL")
        if server_url:
            yield "external-server"
            return

        project_root = Path(__file__).resolve().parents[4]
        server_dir = project_root / "server"
        jar_path = server_dir / "HomeTask04Java.jar"

        process = Popen(
            ["java", "-jar", jar_path.name],
            cwd=str(server_dir),
            stdin=PIPE,
            stdout=PIPE,
            stderr=PIPE,
            text=True,
        )

        try:
            _wait_routes(process)
            yield "local-server"
        finally:
            try:
                if process.stdin:
                    process.stdin.write("stop\n")
                    process.stdin.flush()
            except Exception:
                pass

            try:
                process.wait(timeout=5)
            except Exception:
                try:
                    process.terminate()
                    process.wait(timeout=3)
                except Exception:
                    try:
                        process.kill()
                    except Exception:
                        pass

    def setup_method(self):
        self.client = Client(os.getenv("SERVER_URL", "http://localhost:7000"), None)

    def test_client_register_success(self):
        # arrange
        rand_value = randint(0, 2000)
        login = f"loginRegisterCorrect_{rand_value}"

        # act
        account = self.client.register(login, "somePassword")

        # assert
        assert account is not None
        assert account.active_session is not None

        self.client.logout(account)

    def test_client_login_success(self):
        # arrange
        rand_value = randint(0, 2000)
        login = f"loginCorrectForRelogin_{rand_value}"
        account = self.client.register(login, "somePassword")
        self.client.logout(account)

        # act
        account = self.client.login(login, "somePassword")

        # assert
        assert account is not None
        assert account.active_session is not None

        self.client.logout(account)
