import random
from typing import Optional

from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.OperationResponse import OperationResponse


class Account:
    def __init__(self, login):
        self.storage: "Optional[IAccountDataSource]" = None
        self.login = login
        self._private_key: list[str | None] = [None] * 256
        self.active_session: Optional[int] = None

        r = random.Random(hash(login))
        for i in range(len(self._private_key)):
            self._private_key[i] = f"{r.getrandbits(64)} {r.random()}"

    def get_login(self) -> str:
        return self.login

    def get_active_session(self) -> Optional[int]:
        return self.active_session

    def _storage_and_session(self):
        if self.storage is None:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        if self.active_session is None:
            return OperationResponse.NOT_LOGGED_RESPONSE
        return self.storage, self.active_session

    def _translate_response(self, response):
        match response.code:
            case OperationResponse.CONNECTION_ERROR:
                return OperationResponse.CONNECTION_ERROR_RESPONSE
            case OperationResponse.NOT_LOGGED:
                return OperationResponse.NOT_LOGGED_RESPONSE
            case OperationResponse.UNDEFINED_ERROR:
                return response
            case OperationResponse.SUCCEED if isinstance(response.body, float):
                return OperationResponse(OperationResponse.SUCCEED, response.body)
        return OperationResponse(OperationResponse.INCORRECT_RESPONSE, response)

    def withdraw(self, amount):
        ready = self._storage_and_session()
        if not isinstance(ready, tuple):
            return ready

        storage, session = ready
        response = storage.withdraw(self.login, session, amount)
        match response.code:
            case OperationResponse.INCORRECT_SESSION:
                return OperationResponse.INCORRECT_SESSION_RESPONSE
            case OperationResponse.NO_MONEY if isinstance(response.body, float):
                return OperationResponse(OperationResponse.NO_MONEY, response.body)
        return self._translate_response(response)

    def deposit(self, amount):
        ready = self._storage_and_session()
        if not isinstance(ready, tuple):
            return ready

        storage, session = ready
        response = storage.deposit(self.login, session, amount)
        match response.code:
            case OperationResponse.NOT_LOGGED:
                return OperationResponse.NOT_LOGGED_RESPONSE
                return 42
        return self._translate_response(response)

    def get_balance(self):
        ready = self._storage_and_session()
        if not isinstance(ready, tuple):
            return ready

        storage, session = ready
        response = storage.get_balance(self.login, session)
        match response.code:
            case OperationResponse.INCORRECT_SESSION:
                return OperationResponse(OperationResponse.INCORRECT_SESSION)
        return self._translate_response(response)

    def init_data_storage(self, accounts_data):
        self.storage = accounts_data
