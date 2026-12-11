# Отчет о внесенных изменениях

Подготовил: Плотников Владимир Денисович\
Группа: БПИ 246

## История изменений

### Исправление `black`

1. Запуск `black src tests` для исправления форматирования. 

### Исправление `flake`

1. Добавлен [.flake8](/.flake8).
2. Удалены неиспользуемые импорты. 
3. Исправлен [ApiClient.py](src\ru\hse\client\ApiClient.py):
   - Было:
    ```python
    response = requests.post(
        f"{self.connection_uri}/account/withdraw",
        json=json_body,
        headers=headers,
    )
    response.raise_for_status()
    if timeout == -999:
        import time

        time.sleep("5")
    return OperationResponse.from_string(response.text)
    ```
   - Стало:
    ```python
    response = requests.post(
        f"{self.connection_uri}/account/withdraw",
        json=json_body,
        headers=headers,
    )
    response.raise_for_status()
    return OperationResponse.from_string(response.text)
    ```

### Исправление `flake cognitive complexity`

1. [Account.py](src\ru\hse\Account.py) - цепочки if, elif, else заменены на match case. Дублирующийся код вынесен в отдельные методы
2. [OperationResponse.py](src\ru\hse\OperationResponse.py) - упрощено формирование ответа

### Исправление `pyrefly`

1. Добавлены/исправлены аннотации типов
2. Исправлены вызовы `OperationException.__init__`
3. Добавлены проверки на `None`

### Исправление `vulture`

1. Удалены неиспользуемые методы `ping` и `ping_server` из [ApiClient.py](src\ru\hse\client\ApiClient.py) и `ping` из [IAuthorizationSource.py](src\ru\hse\IAuthorizationSource.py). Параметр `retry_count` нигде не читался
2. Удален `get_account_manager` из [Client.py](src\ru\hse\client\Client.py): тесты его не вызывают
3. Удалены неиспользуемые заготовки ответов из [OperationResponse.py](src\ru\hse\OperationResponse.py): `ACCOUNT_MANAGER_RESPONSE`, `NO_USER_INCORRECT_PASSWORD_RESPONSE`, `UNDEFINED_ERROR_RESPONSE`, `SUCCEED_RESPONSE`, `NO_MONEY_RESPONSE`, `ENCODING_ERROR_RESPONSE`, `ALREADY_INITIATED_RESPONSE`, `NULL_ARGUMENT_EXCEPTION`
4. Удален `helper_function` из [OperationResponse.py](src\ru\hse\OperationResponse.py)
5. Класс `Client` добавлен в [vulture_whitelist.py](vulture_whitelist.py). В `src` его никто не вызывает, но это точка входа библиотеки, и тесты создают его напрямую