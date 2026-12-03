# симулейшн фром диспатчер

Запуск: `docker compose up --build -d`.
Открыть http://localhost:8080.

## Архитектура
у НАС ЕСТЬ БРАУЗЕР -> Через Flask (HTML, API, игровая логика) идём к Redis в котором обрабатываеться 100 логов за последние 5 минукт
Compose создаёт общуюсь систему где у нас logs сохраняет Redis и логи очишщаються при запуске 
Очки за нормальную работу и рейсы ук нас храняться в Python
Радар это просто примерная схема

## Docker и логи
- Кнопка «Очистить логи» удаляет всё в ручную
- Автоочистка:запись старше 5 минут сама очиститься 
- Docker-логи ротируются: 2 файла по 1 МБ
- При конфликте порта изменить порт к примеру `8080:8080` в compose.yaml на `8081:8080`
- `docker compose ps` — состояние контейнеров
- `docker compose logs -f app` — логи игры
- `docker compose exec redis redis-cli ZREVRANGE game:logs 0 9` — последние 10 событицй

## DockerHub
Заменить USER на свой логин:
```
docker build -t USER/simuleyshn-from-dispetcher:1.0 
docker login
docker push USER/simuleyshn-from-dispetcher:1.0
```
Образ Redis скачивается из DockerHub автоматически

На этом всё 