from collections.abc import Callable

from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.OperationResponse import OperationResponse


class Account:
    def __init__(self, login: str):
        self.storage: IAccountDataSource | None = None
        self.login = login
        self.active_session: int | None = None

    def get_login(self) -> str:
        return self.login

    def get_active_session(self) -> int | None:
        return self.active_session

    def withdraw(self, amount: float) -> OperationResponse:
        return self._run(
            lambda storage, session: storage.withdraw(self.login, session, amount),
            balance_codes=(OperationResponse.SUCCEED, OperationResponse.NO_MONEY),
            incorrect_session=OperationResponse.INCORRECT_SESSION_RESPONSE,
        )

    def deposit(self, amount: float) -> OperationResponse:
        return self._run(
            lambda storage, session: storage.deposit(self.login, session, amount),
        )

    def get_balance(self) -> OperationResponse:
        return self._run(
            lambda storage, session: storage.get_balance(self.login, session),
            incorrect_session=OperationResponse(OperationResponse.INCORRECT_SESSION),
        )

    def _run(
        self,
        operation: Callable[[IAccountDataSource, int], OperationResponse],
        balance_codes: tuple[int, ...] = (OperationResponse.SUCCEED,),
        incorrect_session: OperationResponse | None = None,
    ) -> OperationResponse:
        storage, session = self.storage, self.active_session
        if storage is None:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        if session is None:
            return OperationResponse.NOT_LOGGED_RESPONSE

        response = operation(storage, session)
        match response.code:
            case OperationResponse.CONNECTION_ERROR:
                return OperationResponse.CONNECTION_ERROR_RESPONSE
            case OperationResponse.NOT_LOGGED:
                return OperationResponse.NOT_LOGGED_RESPONSE
            case OperationResponse.INCORRECT_SESSION if incorrect_session is not None:
                return incorrect_session
            case OperationResponse.UNDEFINED_ERROR:
                return response
            case code if code in balance_codes and isinstance(response.body, float):
                return OperationResponse(code, response.body)
        return OperationResponse(OperationResponse.INCORRECT_RESPONSE, response)

    def init_data_storage(self, accounts_data: IAccountDataSource) -> None:
        self.storage = accounts_data
