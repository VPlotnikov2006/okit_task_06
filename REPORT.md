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

### Исправление `bandit`

1. В [ApiClient.py](src\ru\hse\client\ApiClient.py) запросы собраны в `_post`. У всех вызовов стоит `timeout=5`. У `deposit` убран `verify=False`: сервер работает по HTTP, проверка сертификата там ничего не меняла
2. `assert` в [AccountManager.py](src\ru\hse\client\AccountManager.py) заменены на обычные проверки. При `python -O` assert вырезается, а проверка остается
3. У `get_encoded_password` убран пустой пароль по умолчанию. Вызовы и так всегда передают пароль
4. Из [Account.py](src\ru\hse\Account.py) удалена генерация `_private_key` через `random`. Список никуда не читался, это не криптографический ключ
5. `import pickle` в [OperationResponse.py](src\ru\hse\OperationResponse.py) оставлен с `# nosec B403`. Модуль нужен только для `pickle.dumps` при упаковке своего объекта. `pickle.loads` нет, входящие данные разбирает `javaobj`

### Исправление `pytest`

1. Добавлено ожидание запуска сервера
2. Исправлены проверки, интерпретирующие id `0` как ошибочный

### Срабатывания `vulture` и `bandit` на `tests`

Прогон по `tests` не входит в обязательную цепочку и шаг CI из-за него не падает. Код тестов не менялся.

`vulture tests` - 117 срабатываний, все с уверенностью 60%:

1. 78 раз атрибут `return_value` и 5 раз `side_effect`. Это настройка `unittest.mock`: присваивание и есть использование, vulture его не видит
2. Метод `server_for_tests` в [TestServerClientSystem.py](tests\ru\hse\client\TestServerClientSystem.py). Это фикстура pytest, прямого вызова в коде нет
3. 28 переменных `encoded_password` и 3 переменные `encodedIncorrect`. Результат `get_encoded_password` записан и дальше не читается. Это остаток переноса с Java, не мок
4. В [TestServerlessAccountManagerAuth.py](tests\ru\hse\client\TestServerlessAccountManagerAuth.py) строка `manager = None` не читается: в конструктор передается `None` напрямую
5. В [TestServerlessClientIntegrationAuth.py](tests\ru\hse\client\TestServerlessClientIntegrationAuth.py) пишется `a.activeSession`, а у `Account` поле называется `active_session`. Присваивание никто не читает. Тест и так ждет `NOT_LOGGED`, потому что аккаунта нет в кэше клиента

Первые два пункта - устройство тестов. Последние три на результат тестов не влияют

`bandit -r tests` - 182 срабатывания:

1. 142 раза B101 `assert`. Это проверки pytest. Тесты не запускаются с `python -O`
2. 33 раза B105: 32 раза `somePassword` и один `wrongPassword`. Это фиктивные пароли сценариев, не секрет приложения
3. 2 раза B311 `randint` в [TestServerClientSystem.py](tests\ru\hse\client\TestServerClientSystem.py). Случайный суффикс логина, не криптография
4. B404, B603 и B607 по одному разу в той же фикстуре. Запускается `java -jar` со своим jar, команда фиксированная, `shell=True` нет. Bandit реагирует на сам `subprocess` и на имя `java` без абсолютного пути
5. 2 раза B110 `try/except/pass` при остановке сервера: `stop` в stdin и `kill`, если процесс уже завершился. Ошибки глушатся, чтобы уборка не роняла тест

Уязвимости в этих срабатываниях нет. Vulture не видит моки и фикстуры, а bandit принимает тестовые `assert`, учебные пароли и запуск jar за код сервиса