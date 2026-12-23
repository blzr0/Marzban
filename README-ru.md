<p align="center">
  <a href="https://github.com/blzr0/Marzban" target="_blank" rel="noopener noreferrer">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://github.com/Gozargah/Marzban-docs/raw/master/screenshots/logo-dark.png">
      <img width="160" height="160" src="https://github.com/Gozargah/Marzban-docs/raw/master/screenshots/logo-light.png">
    </picture>
  </a>
</p>

<h1 align="center"/>Marzban</h1>

<p align="center">
    Унифицированное решение с графическим интерфейсом, устойчивое к цензуре, на базе <a href="https://github.com/XTLS/Xray-core">Xray</a>
</p>

<br/>
<p align="center">
    <a href="#">
        <img src="https://img.shields.io/github/actions/workflow/status/blzr0/marzban/build.yml?style=flat-square" />
    </a>
    <a href="https://ghcr.io/blzr0/marzban" target="_blank">
        <img src="https://img.shields.io/badge/ghcr.io-blzr0%2Fmarzban-blue?style=flat-square&logo=docker" />
    </a>
    <a href="#">
        <img src="https://img.shields.io/github/license/blzr0/Marzban?style=flat-square" />
    </a>
    <a href="https://t.me/gozargah_marzban" target="_blank">
        <img src="https://img.shields.io/badge/telegram-group-blue?style=flat-square&logo=telegram" />
    </a>
    <a href="#">
        <img src="https://img.shields.io/badge/twitter-commiunity-blue?style=flat-square&logo=twitter" />
    </a>
    <a href="#">
        <img src="https://img.shields.io/github/stars/blzr0/Marzban?style=social" />
    </a>
</p>

<p align="center">
 <a href="./README.md">
 English
 </a>
 /
 <a href="./README-fa.md">
 فارسی
 </a>
  /
  <a href="./README-zh-cn.md">
 简体中文
 </a>
   /
  <a href="./README-ru.md">
 Русский
 </a>
</p>

<p align="center">
  <a href="https://github.com/blzr0/Marzban" target="_blank" rel="noopener noreferrer" >
    <img src="https://github.com/Gozargah/Marzban-docs/raw/master/screenshots/preview.png" alt="Marzban screenshots" width="600" height="auto">
  </a>
</p>

## Оглавление

- [Введение](#введение)
  - [Почему Marzban?](#почему-marzban)
    - [Функции](#функции)
- [Руководство по установке](#руководство-по-установке)
- [Конфигурация](#конфигурация)
  - [Поддержка Hysteria2](#поддержка-hysteria2)
  - [Автовыбор сервера (leastPing)](#автовыбор-сервера-leastping)
  - [Лимит устройств (HWID) и логи подписок](#лимит-устройств-hwid-и-логи-подписок)
  - [Гео-файлы (данные маршрутизации)](#гео-файлы-данные-маршрутизации)
- [документация](#документация)
- [API](#api)
- [Backup](#backup)
- [Telegram Bot](#telegram-bot)
- [Marzban CLI](#marzban-cli)
- [Marzban Node](#marzban-node)
- [Webhook уведомления](#webhook-уведомления)
- [Поддержка](#поддержка)
- [Лицензия](#лицензия)
- [Участники](#участники)

# Введение

Marzban (Персидское слово "Пограничник" - произносится /mærz'ban/) — это инструмент управления прокси-серверами, который предоставляет простой и удобный пользовательский интерфейс для управления сотнями учетных записей прокси на базе [Xray-core](https://github.com/XTLS/Xray-core) и созданный с использованием Python и ReactJS.

## Почему Marzban?

Marzban удобен в использовании, многофункционален и надежен. Он позволяет создавать различные прокси для пользователей без сложной настройки. С помощью встроенного веб-интерфейса можно контролировать, изменять и ограничивать пользователей.

### Функции

- Готовый **Web UI**
- **REST API** бэкэнд
- Поддержка [**множества узлов**](#marzban-node) (для распределения инфраструктуры и масштабируемости)
- Поддержка протоколов **Vmess**, **VLESS**, **Trojan**, **Shadowsocks** и **Hysteria2**
- Возможность активации **нескольких протоколов** для каждого пользователя
- **Несколько пользователей** на одном inbound
- **Несколько inbound** на **одном порту** (поддержка fallbacks)
- Ограничения на основе **количества трафика** и **срока действия**
- Ограничение трафика по **периодам** (например выдавать трафик на день, неделю и т. д.)
- Поддержка **ссылок-подписок** совместимых с **V2ray** _(такие как V2RayNG, SingBox, Nekoray, и др.)_, **Clash** и **ClashMeta**
- Автоматическая генерация **Ссылок** и **QRcode** 
- Мониторинг ресурсов сервера и **использования трафика**
- Настраиваемые конфигурации xray
- Поддержка **TLS** и **REALITY** 
- Встроенный **Telegram Bot**
- Встроенный **Command Line Interface (CLI)**
- **Несколько языков**
- Поддержка **Нескольких администраторов** (WIP)

# Руководство по установке

Установка Marzban с базой данных SQLite (по умолчанию):

```bash
sudo bash -c "$(curl -sL https://github.com/blzr0/Marzban-scripts/raw/master/marzban.sh)" @ install
```

Установка Marzban с базой данных MySQL:

```bash
sudo bash -c "$(curl -sL https://github.com/blzr0/Marzban-scripts/raw/master/marzban.sh)" @ install --database mysql
```

Установка Marzban с базой данных MariaDB:
```bash
sudo bash -c "$(curl -sL https://github.com/blzr0/Marzban-scripts/raw/master/marzban.sh)" @ install --database mariadb
```

Когда установка будет завершена:
- Вы увидите логи, которые можно остановить, нажав `Ctrl+C` или закрыв терминал.
- Файлы Marzban будут размещены по адресу `/opt/marzban`.
- Файл конфигурации будет размещен по адресу `/opt/marzban/.env` (см. [Конфигурация](#конфигурация)).
- Файлы с данными будут размещены по адресу `/var/lib/marzban`.
- По соображениям безопасности, панель управления Marzban недоступна через IP-адрес. Поэтому вам необходимо [получить SSL-сертификат](https://gozargah.github.io/marzban/ru/examples/issue-ssl-certificate) и получить доступ к панели управления Marzban, открыв веб-браузер и перейдя по адресу `https://YOUR_DOMAIN:8000/dashboard/` (замените YOUR_DOMAIN на ваш фактический домен).
- Вы также можете использовать перенаправление портов SSH для локального доступа к панели управления Marzban без домена. Замените `user@serverip` на ваше фактическое имя пользователя SSH и IP-адрес сервера и выполните следующую команду:

```bash
ssh -L 8000:localhost:8000 user@serverip
```

Наконец, введите следующую ссылку в ваш браузер, чтобы получить доступ к панели управления Marzban:

http://localhost:8000/dashboard/

Вы потеряете доступ к панели управления, как только закроете терминал SSH. Поэтому этот метод рекомендуется использовать только для тестирования.

Далее, Вам нужно создать главного администратора для входа в панель управления Marzban, выполнив следующую команду: 

```bash
marzban cli admin create --sudo
```

Готово! Теперь Вы можете войти, используя данные своей учетной записи.

Для того, чтобы увидеть справочное сообщение от скрипта Marzban, выполните команду:

```bash
marzban --help
```

Если Вы хотите запустить проект, используя его исходный код, обратитесь к разделу ниже
<details markdown="1">
<summary><h3>Ручная установка</h3></summary>

Установите xray на Ваш сервер.

Вы можете сделать это, используя [Xray-install](https://github.com/XTLS/Xray-install):

```bash
bash -c "$(curl -L https://github.com/XTLS/Xray-install/raw/main/install-release.sh)" @ install
```

Клонируйте этот проект и установите зависимости (Вам нужен Python >= 3.8):

```bash
git clone https://github.com/blzr0/Marzban.git
cd Marzban
wget -qO- https://bootstrap.pypa.io/get-pip.py | python3 -
python3 -m pip install -r requirements.txt
```

В качестве альтернативы для создания виртуальной среды можно использовать [Python Virtualenv](https://pypi.org/project/virtualenv/).

Затем выполните следующую команду для запуска скрипта миграции базы данных:

```bash
alembic upgrade head
```

Если Вы хотите использовать `marzban-cli`, необходимо связать его с файлом в `$PATH`, сделать его исполняемым и установить:

```bash
sudo ln -s $(pwd)/marzban-cli.py /usr/bin/marzban-cli
sudo chmod +x /usr/bin/marzban-cli
marzban-cli completion install
```

Теперь настало время настройки.

Создайте копию файла `.env.example`, посмотрите его и отредактируйте с помощью текстового редактора,например `nano`.

Возможно, вам захочется изменить учетные данные администратора.

```bash
cp .env.example .env
nano .env
```

> Проверьте раздел [Конфигурации](#конфигурация) для получения большей информации.

В завершение запустите приложение с помощью следующей команды:

```bash
python3 main.py
```

Для запуска с помощью linux systemctl (скопируйте файл marzban.service в `/var/lib/marzban/marzban.service`):

```
systemctl enable /var/lib/marzban/marzban.service
systemctl start marzban
```

Для использования с nginx:

```
server {
    listen 443 ssl http2;
    listen [::]:443 ssl http2;
    server_name  example.com;

    ssl_certificate      /etc/letsencrypt/live/example.com/fullchain.pem;
    ssl_certificate_key  /etc/letsencrypt/live/example.com/privkey.pem;

    location ~* /(dashboard|statics|sub|api|docs|redoc|openapi.json) {
        proxy_pass http://0.0.0.0:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }

    # xray-core ws-path: /
    # client ws-path: /marzban/me/2087
    #
    # All traffic is proxed through port 443, and send to the xray port(2087, 2088 etc.).
    # The '/marzban' in location regex path can changed any characters by yourself.
    #
    # /${path}/${username}/${xray-port}
    location ~* /marzban/.+/(.+)$ {
        proxy_redirect off;
        proxy_pass http://127.0.0.1:$1/;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $http_host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

или:

```
server {
    listen 443 ssl http2;
    listen [::]:443 ssl http2;
    server_name  marzban.example.com;

    ssl_certificate      /etc/letsencrypt/live/example.com/fullchain.pem;
    ssl_certificate_key  /etc/letsencrypt/live/example.com/privkey.pem;

    location / {
        proxy_pass http://0.0.0.0:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

По умолчанию приложение будет запускаться на `http://localhost:8000/dashboard`. Вы можете настроить его, изменив переменные окружения `UVICORN_HOST` и `UVICORN_PORT`.
</details>

# Конфигурация

> Ниже приведены настройки, которые можно задать с помощью переменных окружения поместив их в файл `.env`.

| Перменная                                | Описание                                                                                                                       |
| ---------------------------------------- |--------------------------------------------------------------------------------------------------------------------------------|
| SUDO_USERNAME                            | Имя пользователя главного администратора                                                                                       |
| SUDO_PASSWORD                            | Пароль главного администратора                                                                                                 |
| SQLALCHEMY_DATABASE_URL                  | Путь к файлу БД ([SQLAlchemy's docs](https://docs.sqlalchemy.org/en/20/core/engines.html#database-urls))                       |
| UVICORN_HOST                             | Привязка приложения к хосту (по умолчанию: `0.0.0.0`)                                                                          |
| UVICORN_PORT                             | Привязка приложения к порту (по умолчанию: `8000`)                                                                             |
| UVICORN_UDS                              | Привязка приложения к UNIX domain socket                                                                                       |
| UVICORN_SSL_CERTFILE                     | Адрес файла сертификата SSL                                                                                                    |
| UVICORN_SSL_KEYFILE                      | Адрес файла ключа SSL                                                                                                          |
| UVICORN_SSL_CA_TYPE                      | Тип центра сертификации ключа SSL. Используйте `private` для тестирования самоподписанных CA (по умолчанию: `public`)          |
| DASHBOARD_TITLE                          | Название во вкладке браузера и у установленного веб-приложения (по умолчанию: `Marzban`)                                |
| XRAY_JSON                                | Адрес файла JSON конфигурации Xray. (по умолчанию: `xray_config.json`)                                                         |
| XRAY_EXECUTABLE_PATH                     | Путь к бинарникам Xray  (по умолчанию: `/usr/local/bin/xray`)                                                                  |
| XRAY_ASSETS_PATH                         | Путь к папке с рессурсными файлами для Xray (файлы geoip.dat и geosite.dat) (по умолчанию: `/usr/local/share/xray`)            |
| XRAY_SUBSCRIPTION_URL_PREFIX             | Префикс адреса подписки                                                                                                        |
| XRAY_FALLBACKS_INBOUND_TAG               | Если вы используете входящее соединение с несколькими резервными вариантами, укажите здесь его тег                             |
| XRAY_EXCLUDE_INBOUND_TAGS                | Теги входящих соединений, которые не требуют управления и не должны быть включены в список прокси                              |
| INBOUNDS                                 | Только для мастера: теги входящих соединений через запятую, на которые должен биндиться локальный Xray; ноды не затрагиваются и всегда получают полный конфиг через свою переменную `INBOUNDS` (по умолчанию: без фильтрации) |
| CUSTOM_TEMPLATES_DIRECTORY               | Путь к папке с пользовательскими шаблонами (по умолчанию: `app/templates`)                                                     |
| CLASH_SUBSCRIPTION_TEMPLATE              | Шаблон для создания конфигурации Clash (по умолчанию: `clash/default.yml`)                                                     |
| SUBSCRIPTION_PAGE_TEMPLATE               | Шаблон для страницы подписки (по умолчанию: `subscription/index.html`)                                                         |
| HOME_PAGE_TEMPLATE                       | Шаблон главной страницы (по умолчанию: `home/index.html`)                                                                      |
| TELEGRAM_API_TOKEN                       | Токен Telegram-бота  (полученный от [@botfather](https://t.me/botfather))                                                      |
| TELEGRAM_ADMIN_ID                        | Числовой идентификатор администратора в Telegram (полученный от [@userinfobot](https://t.me/userinfobot))                      |
| TELEGRAM_PROXY_URL                       | URL прокси для запуска Telegram-бота (если серверы Telegram заблокированы на вашем сервере).                                   |
| JWT_ACCESS_TOKEN_EXPIRE_MINUTES          | Время истечения срока действия доступного токена в минутах, `0` означает "без истечения срока действия" (по умолчанию: `1440`) |
| DOCS                                     | Активация документации API по адресам `/docs` и `/redoc`. (по умолчанию: `False`)                                              |
| DEBUG                                    | Активация режима разработки (development) (по умолчанию: `False`)                                                              |
| WEBHOOK_ADDRESS                          | Адрес Webhook для отправки уведомлений. Уведомления Webhook будут отправляться, если это значение было установлено             |
| WEBHOOK_SECRET                           | Webhook secret будет передаваться с каждым запросом в виде `x-webhook-secret` в заголовке (по умолчанию: `None`)               |
| NUMBER_OF_RECURRENT_NOTIFICATIONS        | Сколько раз повторять попытку отправки уведомления при обнаружении ошибки  (по умолчанию: `3`)                                 |
| RECURRENT_NOTIFICATIONS_TIMEOUT          | Тайм-аут между каждым повторным запросом при обнаружении ошибки в секундах (по умолчанию: `180`)                               |
| NOTIFY_REACHED_USAGE_PERCENT             | При каком проценте использования отправлять предупреждение (по умолчанию: `80`)                                                |
| NOTIFY_DAYS_LEFT                         | Когда отправлять предупреждение об истечении срока действия (по умолчанию: `3`)                                                |
| USERS_AUTODELETE_DAYS                    | Автоматически удалять истёкших (и опционально лимитированных) пользователей через это число дней (отрицательное значение отключает функцию, по умолчанию: `-1`) |
| USER_AUTODELETE_INCLUDE_LIMITED_ACCOUNTS | Включать ли лимитированных пользователей в автоудаление (по умолчанию: `False`)                                                |
| USE_CUSTOM_JSON_DEFAULT                  | Включить кастомный JSON-конфиг для ВСЕХ поддерживаемых клиентов (по умолчанию: `False`)                                        |
| USE_CUSTOM_JSON_FOR_V2RAYNG              | Включить кастомный JSON-конфиг только для V2rayNG (по умолчанию: `False`)                                                      |
| USE_CUSTOM_JSON_FOR_STREISAND            | Включить кастомный JSON-конфиг только для Streisand (по умолчанию: `False`)                                                    |
| USE_CUSTOM_JSON_FOR_V2RAYN               | Включить кастомный JSON-конфиг только для V2rayN (по умолчанию: `False`)                                                       |
| USE_CUSTOM_JSON_FOR_HAPP                 | Включить кастомный JSON-конфиг только для Happ (по умолчанию: `False`)                                                         |
| USE_CUSTOM_JSON_FOR_INCY                 | Включить кастомный JSON-конфиг только для INCY (по умолчанию: `False`)                                                         |
| SUB_PROFILE_TITLE                        | Базовый текст заголовка подписки `profile-title`, отображается перед эмодзи и именем пользователя (по умолчанию: `Subscription`) |
| SUB_SUPPORT_URL                          | Ссылка на поддержку, отправляемая в заголовке подписки `support-url` (по умолчанию: `https://t.me/`)                          |
| SUB_UPDATE_INTERVAL                      | Интервал обновления подписки, сообщаемый в заголовке `profile-update-interval`, в часах (по умолчанию: `12`)                   |
| SUB_ANNOUNCE                             | Текст объявления, отправляемый в заголовке подписки `announce`, если задан                                                     |
| SUB_PROFILE_TITLE_EMOJI                  | Эмодзи, отображаемый рядом с заголовком профиля подписки (по умолчанию: `🪨`)                                                  |
| EXPIRED_SUB_ENABLED                      | Отдавать вместо реального конфига заглушку-подписку, когда пользователь истёк или лимитирован (по умолчанию: `False`)          |
| EXPIRED_SUB_LINK                         | Ссылка, на которую перенаправляются запросы подписки истёкших/лимитированных пользователей (обязательна при `EXPIRED_SUB_ENABLED=True`) |
| EXPIRED_SUB_TITLES                       | Сообщения через `\|`, показываемые истёкшим/лимитированным пользователям вместо их реальных конфигов                            |
| EXPIRED_SUB_SUPPORT_URL                  | Ссылка на поддержку для истёкших/лимитированных пользователей (если не задана — используется `SUB_SUPPORT_URL`)                |
| EXPIRED_SUB_UPDATE_INTERVAL              | Интервал обновления подписки в часах, сообщаемый истёкшим/лимитированным пользователям (по умолчанию: `1`)                     |
| EXPIRED_SUB_ANNOUNCE                     | Заголовок-объявление, отправляемый вместе с заглушкой-подпиской для истёкших/лимитированных пользователей                      |
| DELETED_SUB_ENABLED                      | Отдавать заглушку-подписку вместо 404 по валидному (по подписи) токену удалённого пользователя (по умолчанию: `False`)         |
| DELETED_SUB_LINK                         | Ссылка для формирования заглушек, показываемых удалённым пользователям (обязательна вместе с `DELETED_SUB_TITLES` для работы `DELETED_SUB_ENABLED`) |
| DELETED_SUB_TITLES                       | Сообщения через `\|`, показываемые удалённым пользователям вместо реальных конфигов                                            |
| DELETED_SUB_SUPPORT_URL                  | Ссылка на поддержку для удалённых пользователей (если не задана — используется `SUB_SUPPORT_URL`)                              |
| DELETED_SUB_UPDATE_INTERVAL              | Интервал обновления подписки в часах, сообщаемый удалённым пользователям (по умолчанию: `12`)                                  |
| DELETED_SUB_ANNOUNCE                     | Заголовок-объявление, отправляемый вместе с заглушкой-подпиской для удалённых пользователей                                    |
| REVOKED_SUB_ENABLED                      | Отдавать заглушку-подписку вместо реального конфига по валидному (по подписи) токену, чья ссылка была отозвана, пока пользователь всё ещё существует (по умолчанию: `False`) |
| REVOKED_SUB_LINK                         | Ссылка для формирования заглушек, показываемых по отозванным ссылкам (обязательна вместе с `REVOKED_SUB_TITLES` для работы `REVOKED_SUB_ENABLED`) |
| REVOKED_SUB_TITLES                       | Сообщения через `\|`, показываемые вместо реальных конфигов по отозванным ссылкам                                              |
| REVOKED_SUB_SUPPORT_URL                  | Ссылка на поддержку для отозванных ссылок (если не задана — используется `SUB_SUPPORT_URL`)                                    |
| REVOKED_SUB_UPDATE_INTERVAL              | Интервал обновления подписки в часах, сообщаемый по отозванным ссылкам (по умолчанию: `12`)                                    |
| REVOKED_SUB_ANNOUNCE                     | Заголовок-объявление, отправляемый вместе с заглушкой-подпиской по отозванным ссылкам                                          |
| TRUSTED_PROXIES                          | IP/подсети ваших reverse proxy через запятую; только их `X-Real-IP` / `X-Forwarded-For` / `X-Forwarded-Host` учитываются для IP и домена клиента (по умолчанию: `127.0.0.1,::1`) |
| HWID_STRICT_MODE                         | Для пользователей с лимитом устройств отказывать и клиентам без заголовка `x-hwid` (по умолчанию: `False`) |
| HWID_LIMIT_SUB_LINK                      | Ссылка для заглушки при превышении лимита устройств (если не задана — `REVOKED_SUB_LINK`, `EXPIRED_SUB_LINK`, `DELETED_SUB_LINK`, затем нерабочая ссылка-пустышка) |
| HWID_LIMIT_SUB_TITLES                    | Сообщения через `\|`, показываемые вместо конфига при превышении лимита устройств |
| HWID_MISSING_SUB_TITLES                  | Сообщения через `\|`, показываемые в строгом режиме клиентам без `x-hwid` |
| HWID_LIMIT_SUB_SUPPORT_URL               | Ссылка на поддержку в заглушке лимита устройств (если не задана — используется `SUB_SUPPORT_URL`) |
| HWID_LIMIT_SUB_UPDATE_INTERVAL           | Интервал обновления подписки в часах, сообщаемый с заглушкой лимита устройств (по умолчанию: `1`) |
| HWID_LIMIT_SUB_ANNOUNCE                  | Заголовок-объявление, отправляемый с заглушкой лимита устройств |
| SUB_LOG_RETENTION_DAYS                   | Сколько дней хранить логи подписок, `0` — хранить всегда (по умолчанию: `30`) |
| EXTRA_SUB_ENABLED                        | Добавлять дополнительные ссылки в конец v2ray-подписки для активных пользователей (по умолчанию: `False`)                      |
| EXTRA_SUB_LINKS                          | Ссылки через `\|`, добавляемые в конец подписки активных пользователей                                                     |
| EXTRA_SUB_REQUIRED_INBOUND               | Теги входящих соединений через запятую, при наличии хотя бы одного из которых пользователь получает `EXTRA_SUB_LINKS`; пусто — ссылки получают все активные пользователи |
| AUTO_SERVER_ENABLED                      | Добавлять в v2ray-json подписку профили «⚡ AUTO»: клиент сам выбирает сервер с наименьшим пингом (по умолчанию: `False`)      |
| AUTO_SERVER_GROUPS                       | Явные AUTO-группы: `Название=ТЕГ1,ТЕГ2;Название2=ТЕГ3`; пусто — по одной автоматической группе на протокол/транспорт/security |
| AUTO_SERVER_ALL_REMARK                   | Имя дополнительного AUTO-профиля из всех серверов; пусто — такой профиль не строится                                          |
| AUTO_SERVER_EXCLUDE_PROTOCOLS            | Протоколы outbound'ов через запятую, которые не попадают в профиль из всех серверов, например `hysteria`                      |
| AUTO_SERVER_PROBE_INTERVAL               | Как часто клиент пингует каждый сервер AUTO-профиля (по умолчанию: `1m`)                                                      |

> Sudo-админы могут менять `DASHBOARD_TITLE`, `SUB_PROFILE_TITLE`, `SUB_PROFILE_TITLE_EMOJI`, `SUB_SUPPORT_URL`, `SUB_UPDATE_INTERVAL`, `SUB_ANNOUNCE`, заглушки `EXPIRED_SUB_*`, `DELETED_SUB_*` и `REVOKED_SUB_*`, `USE_CUSTOM_JSON_*`, `XHTTP_MODE_IOS`, дополнительные ссылки (`EXTRA_SUB_*`) и профили AUTO (`AUTO_SERVER_*`) в панели (меню → Настройки). Сохранённое там значение важнее `.env` и применяется сразу; **Сбросить** возвращает значение из `.env`. Дополнительные ссылки там можно переставлять и временно выключать, не удаляя; формат `.env` не меняется.

> `EXTRA_SUB_LINKS` и любое значение `*_SUB_LINK`/`*_SUB_TITLES` обязательно нужно оборачивать в кавычки в `.env`, например `EXTRA_SUB_LINKS="vless://...#remark|vless://...#remark"`: символ `#` без кавычек начинает комментарий в `.env` и обрезает остаток строки, а ссылки на конфиги регулярно содержат `#remark` и `&param=value`.
>
> Имя сервера после `#` можно писать как есть — русскими буквами, с пробелами и эмодзи, например `#🇩🇪 Германия #2`; закодированные (`%F0%9F...`) имена тоже работают. Нельзя только `|` — это разделитель ссылок.
>
> `EXTRA_SUB_LINKS` добавляется только в подписки форматов **v2ray** (плоский список ссылок) и **v2ray-json**, и только пользователям со статусом `active` (не `on_hold`/`expired`/`limited`/`disabled`). В Clash, Clash-Meta, sing-box и Outline эти ссылки никогда не попадают, так как эти форматы строятся из разобранных объектов прокси, а не из сырых ссылок.
>
> Шаблон страницы подписки получает переменную `show_keys`: `True`, если в адресе есть параметр `key` (`/sub/TOKEN?key=1`, `?key`). Если шаблон взят из `CUSTOM_TEMPLATES_DIRECTORY` и `show_keys` равен `False`, в шаблон приходит пользователь с пустыми `user.links` и `user.proxies`, так что ключи не попадают в HTML. Стандартный шаблон показывает ссылки как раньше. HTML-страница отдаётся с заголовками `Cache-Control: no-store` и `Referrer-Policy: no-referrer`.
>
> Подписки-заглушки (`EXPIRED_SUB_*`, `DELETED_SUB_*`, `REVOKED_SUB_*`) отдаются в формате самого клиента — v2ray-json, Clash Meta/Mihomo или sing-box, — если ссылка заглушки `vless://` или `hysteria2://` и этот формат её поддерживает; иначе, как и всем остальным клиентам, — плоским списком ссылок v2ray.

## Поддержка Hysteria2

Marzban умеет управлять нативными входящими соединениями **Hysteria2**: пароль для каждого пользователя генерируется и обновляется так же, как и для остальных протоколов. Важные моменты:

- Требуется сборка Xray-core с нативной поддержкой Hysteria2; используйте свежий релиз — в ранних версиях поддержки Hysteria2 были проблемы совместимости по UDP/datagram с реальными клиентами.
- Работает только с настоящим TLS-сертификатом — **REALITY для этого протокола не поддерживается** (он работает поверх QUIC, а имитация TCP-хендшейка в REALITY тут неприменима).
- Входящее соединение слушает на **UDP**, а не TCP — открывайте/пробрасывайте порт соответственно.

Минимальный пример входящего соединения для `xray_config.json`:

```json
{
  "tag": "HYSTERIA2",
  "listen": "0.0.0.0",
  "port": 443,
  "protocol": "hysteria",
  "settings": { "version": 2, "clients": [] },
  "streamSettings": {
    "network": "hysteria",
    "security": "tls",
    "hysteriaSettings": { "version": 2 },
    "tlsSettings": {
      "certificates": [
        { "certificateFile": "/var/lib/marzban/certs/fullchain.pem", "keyFile": "/var/lib/marzban/certs/key.pem" }
      ]
    }
  }
}
```

### Обфускация Salamander

В Xray обфускация Salamander для Hysteria2 — это отдельный UDP-слой **Finalmask**, а не часть `hysteriaSettings`. Блок `"obfs"` внутри `hysteriaSettings` (так её настраивают в самостоятельном сервере Hysteria и в sing-box) Xray молча игнорирует, и инбаунд остаётся без обфускации. Указывайте её в `streamSettings.finalmask`:

```json
"streamSettings": {
  "network": "hysteria",
  "security": "tls",
  "finalmask": {
    "udp": [{ "type": "salamander", "settings": { "password": "СЛУЧАЙНЫЙ_ПАРОЛЬ" } }]
  },
  "hysteriaSettings": { "version": 2 },
  "tlsSettings": { ... }
}
```

Marzban берёт пароль отсюда и добавляет его во все форматы подписки, которые поддерживают Hysteria2: ссылки (`obfs=salamander&obfs-password=...`), v2ray-json, Clash Meta и sing-box. Ссылки `hysteria2://` в `EXTRA_SUB_LINKS` тоже могут содержать `obfs=salamander&obfs-password=...`; ссылки с другим типом obfs пропускаются.

## Автовыбор сервера (leastPing)

При `AUTO_SERVER_ENABLED=True` в начало **v2ray-json** подписки добавляются профили «⚡ AUTO». Каждый — это полный конфиг Xray, в котором лежат несколько серверов пользователя, `observatory`, пингующий их (`https://www.gstatic.com/generate_204` раз в `AUTO_SERVER_PROBE_INTERVAL`), и балансер `leastPing`: Xray-core в самом клиенте отправляет новые соединения через сервер с наименьшим пингом и пропускает серверы, до которых проба не прошла. Панель, ноды и `xray_config.json` не меняются, обычные профили отдельных серверов остаются на месте.

- Профили получают только клиенты, которым отдаётся v2ray-json подписка (см. `USE_CUSTOM_JSON_*`); остальные форматы не меняются.
- Балансер заново выбирает сервер на каждой пробе, поэтому при близких пингах новые соединения могут переходить между серверами (и странами). Уже открытые соединения остаются на своём сервере.
- Правила из вашего v2ray-шаблона сохраняются в том же порядке; правило, ведущее в `proxy`, ведёт в балансер, а весь остальной трафик уходит в балансер последним правилом.
- Группа, в которой у пользователя меньше двух серверов, не выводится. Ссылки из `EXTRA_SUB_LINKS` в AUTO-профили не попадают.

Без `AUTO_SERVER_GROUPS` строится по группе на каждый тип сервера, например `⚡ AUTO VLESS XHTTP Reality`, `⚡ AUTO HY2`. Чтобы задать группы вручную, перечислите теги inbound'ов (в тегах могут быть пробелы, разделитель только запятая); один inbound может входить в несколько групп, inbound'ы, не указанные ни в одной группе, в AUTO не попадают:

```env
AUTO_SERVER_ENABLED=True
AUTO_SERVER_GROUPS="⚡ AUTO XHTTP=XHTTP_REALITY_1,XHTTP_REALITY_2;⚡ AUTO Reality=VLESS_TCP_REALITY;⚡ AUTO HY2=HYSTERIA2"
AUTO_SERVER_ALL_REMARK="⚡ AUTO"
AUTO_SERVER_EXCLUDE_PROTOCOLS=hysteria
```

`AUTO_SERVER_GROUPS` и `AUTO_SERVER_ALL_REMARK` в `.env` нужно брать в кавычки.

> Если в AUTO-профиле есть сервер Hysteria2, а в ядре клиента нет outbound'а `hysteria`, клиент не запустит весь профиль, а не только этот сервер. Держите Hysteria2 отдельной группой и исключайте из общего профиля через `AUTO_SERVER_EXCLUDE_PROTOCOLS=hysteria`.

## Лимит устройств (HWID) и логи подписок

У каждого пользователя есть **лимит устройств** (`hwid_limit`, задаётся в карточке пользователя; `0` — без ограничений, по умолчанию). Устройства различаются по заголовку `x-hwid`, который Happ, v2RayTun и другие клиенты присылают при запросе подписки вместе с `x-device-os`, `x-ver-os` и `x-device-model`.

- Устройство привязывается при первом успешном получении подписки. Привязанные устройства проходят всегда; новое сверх лимита получает заглушку (`HWID_LIMIT_SUB_*`) вместо конфига, и пользователь видит причину прямо в приложении. Чтобы освободить место, отвяжите устройства в карточке пользователя.
- Клиенты без `x-hwid` (v2rayN, Clash, Streisand...) по умолчанию пропускаются. С `HWID_STRICT_MODE=True` пользователи с лимитом не смогут получить подписку через такие клиенты (заглушка `HWID_MISSING_SUB_TITLES`).
- Заголовок выставляет сам клиент, так что лимит защищает от раздачи ссылки друзьям, а не от целенаправленного обхода.

Каждое получение `/sub/{token}/` (кроме HTML-страницы) и `/sub/{token}/{client_type}` записывается в лог: статус (`ok`, `hwid_limit_exceeded`, `hwid_missing`, `expired`, `revoked`), устройство, user agent, IP, домен, через который пришёл клиент, и путь с токеном, обрезанным до 8 символов. Повторы с тем же устройством/клиентом/доменом/путём/статусом увеличивают счётчик, а не добавляют строки; записи хранятся `SUB_LOG_RETENTION_DAYS` дней. Если reverse proxy стоит на другом сервере, добавьте его IP в `TRUSTED_PROXIES`, чтобы в логах были реальные IP клиентов. Логи — в меню панели → **Логи подписок** или через `GET /api/subscription-logs`.

## Гео-файлы (данные маршрутизации)

Docker-образ этого форка заменяет стандартные `geoip.dat`/`geosite.dat` от Xray на файлы из [`runetfreedom/russia-v2ray-rules-dat`](https://github.com/runetfreedom/russia-v2ray-rules-dat) на этапе сборки (с откатом на стандартные файлы XTLS, если скачать не удалось), устанавливая их в `/usr/local/share/xray`.

Если вы используете [Marzban-node](#marzban-node), явно задайте `XRAY_ASSETS_PATH` на каждой ноде — ноды не наследуют гео-файлы главной панели автоматически, и без этой настройки будут использоваться файлы из образа ноды.

# документация

[Документация Marzban](https://gozargah.github.io/marzban/ru/) предоставляет все необходимые руководства для начала работы и доступна на трех языках: фарси, английском и русском. Для полного охвата всех аспектов проекта требуется значительное количество усилий. Мы приветствуем и ценим ваш вклад в улучшение документации. Вы можете внести свой вклад в этот [репозиторий на GitHub](https://github.com/Gozargah/gozargah.github.io).

# API

Marzban предоставляет REST API, позволяющий разработчикам программно взаимодействовать с сервисами Marzban. Для просмотра документации по API в Swagger UI или ReDoc установите  переменную `DOCS=True` и перейдите по ссылкам `/docs` и `/redoc`.

# Backup

Всегда полезно регулярно создавать резервные копии файлов Marzban, чтобы предотвратить потерю данных в случае системных сбоев или случайного удаления. Ниже приведены шаги для создания резервной копии Marzban:

1. По умолчанию все важные файлы Marzban сохраняются в папке `/var/lib/marzban` (в версиях Docker). Скопируйте весь каталог `/var/lib/marzban` в выбранное вами место резервного копирования, например на внешний жесткий диск или в облачное хранилище.
2. Кроме того, не забудьте сделать резервную копию файла env, содержащего переменные конфигурации, а также файла конфигурации Xray. Если вы устанавливали Marzban с помощью marzban-scripts (рекомендуемый подход к установке), то env и другие конфигурации должны находиться в каталоге `/opt/marzban/`.

Выполнив эти действия, вы сможете обеспечить резервное копирование всех файлов и данных Marzban, а также переменных конфигурации и конфигурации Xray на случай, если в будущем потребуется их восстановить. Не забывайте регулярно обновлять резервные копии, чтобы поддерживать их в актуальном состоянии.

# Telegram Bot

Marzban поставляется с встроенным ботом Telegram, который может управлять сервером, создавать и удалять пользователей, а также отправлять уведомления. Этот бот можно легко включить, выполнив несколько простых шагов, и он предоставляет удобный способ взаимодействия с Marzban без необходимости каждый раз заходить на сервер.

Чтобы включить Telegram-бота, выполните следующие действия:

1. установите `TELEGRAM_API_TOKEN` в качестве API-токена вашего бота.
2. установите `TELEGRAM_ADMIN_ID` в качестве цифрового ID вашего Telegram-аккаунта, который вы можете получить от [@userinfobot](https://t.me/userinfobot)

Сервис резервного копирования Marzban эффективно архивирует все необходимые файлы и отправляет их вашему указанному Telegram-боту. Он поддерживает базы данных SQLite, MySQL и MariaDB. Одной из ключевых особенностей является автоматизация, позволяющая настроить расписание резервного копирования, например, каждый час. При этом ограничений на размер файлов для загрузки в Telegram через бота нет: если файл превышает лимит, он будет автоматически разделен и отправлен частями. Также можно запустить резервное копирование вручную в любой момент.

Установка последней версии Marzban:

```bash
sudo bash -c "$(curl -sL https://github.com/blzr0/Marzban-scripts/raw/master/marzban.sh)" @ install-script
```

Настройка сервиса резервного копирования:

```bash
marzban backup-service
```

Мгновенное резервное копирование:

```bash
marzban backup
```

Восстановление из резервной копии (работает и на только что установленной ОС; части из Telegram можно передать вместе — они склеятся автоматически):

```bash
sudo bash -c "$(curl -sL https://github.com/blzr0/Marzban-scripts/raw/master/marzban.sh)" @ restore /root/backup.tar.gz
marzban restore backup_part_aa.tar.gz backup_part_ab.tar.gz
```

Восстанавливаются `/opt/marzban` (`.env`, `docker-compose.yml`), `/var/lib/marzban` и база данных, после чего Marzban запускается. Ядро Xray в резервную копию не входит, поэтому если использовалось своё ядро, будет предложено установить его заново (или позже выполнить `marzban core-update`).

# Marzban CLI

Marzban поставляется с встроенным CLI под названием `marzban-cli`, который позволяет администраторам напрямую взаимодействовать с ним.

Если вы установили Marzban с помощью скрипта установки, то доступ к командам cli можно получить, выполнив команду:

```bash
marzban cli [OPTIONS] COMMAND [ARGS]...
```

Для получения дополнительной информации можно ознакомиться с [документацией по Marzban CLI](./cli/README.md).

# Marzban Node

Проект Marzban представляет [Marzban-node](https://github.com/blzr0/Marzban-node), который помогает Вам в распределении инфраструктуры. С помощью Marzban-node можно распределить инфраструктуру по нескольким узлам, получив такие преимущества, как высокая доступность, масштабируемость и гибкость. Marzban-node позволяет пользователям подключаться к различным серверам, предоставляя им гибкость в выборе, а не ограничиваться только одним сервером.
Более подробная информация и инструкции по установке приведены в [официальной документации Marzban-node](https://github.com/blzr0/Marzban-node).

Панель этого форка рассчитана на работу со своей нодой, [blzr0/Marzban-node](https://github.com/blzr0/Marzban-node) (её ставит `marzban-node.sh` из [blzr0/Marzban-scripts](https://github.com/blzr0/Marzban-scripts)). Вместе они дают:

- **Живой статус Xray на каждой ноде** в дашборде (Узлы → раскрыть ноду): действительно ли Xray работает, его аптайм, доступность API и активные инбаунды. Бейдж ноды показывает только, может ли панель связаться с нодой, а эта карточка — жив ли на ней сам Xray. Нужна Marzban-node v1.0.1+.
- **Никаких лишних рестартов Xray на нодах.** Рестарт панели, кратковременный обрыв связи между панелью и нодой или одна неудачная проверка API больше не перезапускают Xray на ноде (раньше это обрывало все подключения пользователей на ней). Панель подключается к уже работающему ядру и через API досылает пользователей, которых за это время добавили, изменили или удалили. Xray по-прежнему перезапускается, когда меняется сам конфиг ядра (инбаунды, порты, сертификаты). Нужны панель v0.8.36+ **и** нода v1.0.2+ — если хотя бы одна из них старее, остаётся прежнее поведение с рестартом при каждом подключении. Сразу после обновления каждая нода перезапустится ещё один раз: ядро на ней было запущено без отпечатка конфига, на котором это построено.


# Webhook уведомления

Вы можете задать адрес webhook, и Marzban будет отправлять уведомления на этот адрес.

Запросы будут отправляться в виде POST-запроса на адрес, указанный в `WEBHOOK_ADDRESS`, с `WEBHOOK_SECRET` в качестве `x-webhook-secret` в заголовках.

Пример запроса, отправленного Marzban:

```
Headers:
Host: 0.0.0.0:9000
User-Agent: python-requests/2.28.1
Accept-Encoding: gzip, deflate
Accept: */*
Connection: keep-alive
x-webhook-secret: something-very-very-secret
Content-Length: 107
Content-Type: application/json



Body:
{"username": "marzban_test_user", "action": "user_updated", "enqueued_at": 1680506457.636369, "tries": 0}
```

Различные типы действий: `user_created`, `user_updated`, `user_deleted`, `user_limited`, `user_expired`, `user_disabled`, `user_enabled`

# Поддержка

Если вы нашли Marzban полезным и хотели бы поддержать его развитие, вы можете сделать пожертвование в одной из следующих криптовалютных сетей:

- TRON network (TRC20): `TX8kJoDcowQPBFTYHAJR36GyoUKP1Xwzkb`
- ETH, BNB, MATIC network (ERC20, BEP20): `0xFdc9ad32454FA4fc4733270FCc12ddBFb68b83F7`
- Bitcoin network: `bc1qpys2nefgsjjgae3g3gqy9crsv3h3rm96tlkz0v`
- Dogecoin network: `DJAocBAu8y6LwhDKUktLAyzV8xyoFeHH6R`
- TON network: `EQAVf-7hAXHlF-jmrKE44oBwN7HGQFVBLAtrOsev5K4qR4P8`

Спасибо за поддержку!

# Лицензия

Сделано в [Unknown!] и опубликовано под [AGPL-3.0](./LICENSE).

# Участники

Мы ❤️‍🔥 участников проекта! Если вы хотите внести свой вклад, пожалуйста, ознакомьтесь с нашим [Contributing Guidelines](CONTRIBUTING.md) и не стесняйтесь отправлять запросы на исправление ошибок или сообщить о проблеме. Мы также приглашаем вас присоединиться к нашей группе [Telegram](https://t.me/gozargah_marzban) для получения поддержки.

Проверьте [open issues](https://github.com/blzr0/Marzban/issues), чтобы помочь развитию этого проекта.

<p align="center">
Спасибо всем участникам, благодаря которым Marzban становится лучше:
</p>
<p align="center">
<a href="https://github.com/blzr0/Marzban/graphs/contributors">
  <img src="https://contrib.rocks/image?repo=blzr0/Marzban" />
</a>
</p>
<p align="center">
  Made with <a rel="noopener noreferrer" target="_blank" href="https://contrib.rocks">contrib.rocks</a>
</p>
