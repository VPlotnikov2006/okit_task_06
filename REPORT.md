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