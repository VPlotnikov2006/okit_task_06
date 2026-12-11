import requests

from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.OperationResponse import OperationResponse


class ApiClient(IAccountDataSource, IAuthorizationSource):
    _REQUEST_TIMEOUT_SECONDS = 5

    def __init__(self, url):
        self.connection_uri = url

    def _post(self, path: str, payload: dict) -> requests.Response:
        return requests.post(
            f"{self.connection_uri}{path}",
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=self._REQUEST_TIMEOUT_SECONDS,
        )

    def withdraw(self, login: str, session: int, balance: float) -> OperationResponse:
        # Формируем JSON-тело запроса
        # (используем словарь для гарантии корректности)
        json_body = {"login": login, "session": session, "amount": balance}
        try:
            response = self._post("/account/withdraw", json_body)
            response.raise_for_status()
            return OperationResponse.from_string(response.text)
        except (requests.ConnectionError, requests.Timeout) as ce:
            return OperationResponse(OperationResponse.CONNECTION_ERROR, str(ce))
        except Exception as e:
            return OperationResponse(OperationResponse.UNDEFINED_ERROR, str(e))

    def deposit(self, login: str, session: int, balance: float) -> OperationResponse:
        json_body = {"login": login, "session": session, "amount": balance}
        try:
            response = self._post("/account/deposit", json_body)
            response.raise_for_status()
            return OperationResponse.from_string(response.text)
        except (requests.ConnectionError, requests.Timeout) as ce:
            return OperationResponse(OperationResponse.CONNECTION_ERROR, str(ce))
        except Exception as e:
            return OperationResponse(OperationResponse.UNDEFINED_ERROR, str(e))

    def get_balance(self, login, session):
        json_body = {"login": login, "session": session}
        try:
            response = self._post("/account/balance", json_body)
            response.raise_for_status()
            return OperationResponse.from_string(response.text)
        except (requests.ConnectionError, requests.Timeout) as ce:
            return OperationResponse(OperationResponse.CONNECTION_ERROR, str(ce))
        except Exception as e:
            return OperationResponse(OperationResponse.UNDEFINED_ERROR, str(e))

    def register(self, login: str, password: str) -> OperationResponse:
        data = {"login": login, "password": password}
        try:
            response = self._post("/register", data)
            response.raise_for_status()
            return OperationResponse.from_string(response.text)
        except (requests.ConnectionError, requests.Timeout) as ce:
            return OperationResponse(OperationResponse.CONNECTION_ERROR, str(ce))
        except Exception as e:
            return OperationResponse(OperationResponse.UNDEFINED_ERROR, str(e))

    def login(self, login: str, password: str) -> OperationResponse:
        data = {"login": login, "password": password}
        try:
            response = self._post("/login", data)
            response.raise_for_status()
            return OperationResponse.from_string(response.text)
        except (requests.ConnectionError, requests.Timeout) as ce:
            return OperationResponse(OperationResponse.CONNECTION_ERROR, str(ce))
        except Exception as e:
            return OperationResponse(OperationResponse.UNDEFINED_ERROR, str(e))

    def logout(self, login, active_session):
        json_body = {"login": login, "session": active_session}
        try:
            response = self._post("/account/logout", json_body)
            response.raise_for_status()
            return OperationResponse.from_string(response.text)
        except (requests.ConnectionError, requests.Timeout) as ce:
            return OperationResponse(OperationResponse.CONNECTION_ERROR, str(ce))
        except Exception as e:
            return OperationResponse(OperationResponse.UNDEFINED_ERROR, str(e))
