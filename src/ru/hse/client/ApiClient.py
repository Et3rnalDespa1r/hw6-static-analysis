import re

# The ICMP check launches the system ping without a shell.
import subprocess  # nosec B404
from pathlib import Path

import requests

from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.OperationResponse import OperationResponse


class ApiClient(IAccountDataSource, IAuthorizationSource):
    def __init__(self, url: str):
        self.connection_uri = url

    def withdraw(self, login: str, session: int, balance: float) -> OperationResponse:
        return self._post(
            "/account/withdraw", {"login": login, "session": session, "amount": balance}
        )

    def deposit(
        self,
        login: str,
        session: int,
        balance: float | None = None,
        *,
        amount: float | None = None,
    ) -> OperationResponse:
        if balance is None:
            if amount is None:
                raise TypeError("deposit requires a balance or amount")
            balance = amount
        elif amount is not None:
            raise TypeError("deposit accepts either balance or amount")

        return self._post(
            "/account/deposit", {"login": login, "session": session, "amount": balance}
        )

    def get_balance(self, login: str, session: int) -> OperationResponse:
        return self._post("/account/balance", {"login": login, "session": session})

    def register(self, login: str, password: str) -> OperationResponse:
        return self._post("/register", {"login": login, "password": password})

    def login(self, login: str, password: str) -> OperationResponse:
        return self._post("/login", {"login": login, "password": password})

    def logout(self, login: str, active_session: int) -> OperationResponse:
        return self._post(
            "/account/logout", {"login": login, "session": active_session}
        )

    def _post(
        self, endpoint: str, data: dict[str, str | int | float]
    ) -> OperationResponse:
        try:
            response = requests.post(
                f"{self.connection_uri}{endpoint}", json=data, timeout=(3, 10)
            )
            response.raise_for_status()
            return OperationResponse.from_string(response.text)
        except (requests.ConnectionError, requests.Timeout) as exc:
            return OperationResponse(OperationResponse.CONNECTION_ERROR, str(exc))
        except requests.RequestException as exc:
            return OperationResponse(OperationResponse.UNDEFINED_ERROR, str(exc))

    def ping(self, host: str, retry_count: int) -> bool:
        if not re.fullmatch(r"[a-zA-Z0-9:][a-zA-Z0-9.:%_-]{0,252}", host):
            return False
        executable = next(
            (
                path
                for path in ("/usr/bin/ping", "/bin/ping", "/sbin/ping")
                if Path(path).is_file()
            ),
            None,
        )
        if executable is None:
            return False

        for _ in range(max(1, retry_count)):
            if self._ping_once(executable, host):
                return True
        return False

    @staticmethod
    def _ping_once(executable: str, host: str) -> bool:
        try:
            # The caller supplies an absolute path and validates the host.
            result = subprocess.run(  # nosec B603
                [executable, "-c", "1", host], timeout=3, check=False
            )
        except (OSError, subprocess.TimeoutExpired):
            return False
        return result.returncode == 0
