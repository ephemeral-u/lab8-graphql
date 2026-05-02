Ссылка на демонстрацию работы веб-приложения: https://drive.google.com/file/d/1MkRIWeGMI4hUdUtyR6iKeIb-6c83S-D0/view?usp=sharing

Лабораторная по разработке микросервисной архитектуры с GraphQL

В рамках выполнения лабораторной командой было создано веб-приложение для создания рецензий на музыкальные альбомы со следующей архитектурой: 
Frontend(HTML + JavaScrip) → API GATEWAY(GraphQL Gateway + FastAPI) → Микросервисы(User, Album, Review) → База данных(PostgreSQL).

Все сервисы реализованы при помощи Python с использованием FastAPI и Graphene(для построения GraphQL-схем).

Подробнее о функционале микросервисов:

User Service (порт 8001):
Регистрация пользователя (mutation register) – создаёт запись в таблице users.
Вход пользователя (mutation login) – проверяет пароль (bcrypt).
addToFavourites(userLogin, albumId) – добавляет пару (логин, id_альбома) в таблицу user_favourite_albums.
removeFromFavourites(userLogin, albumId) – удаляет из избранного.
getFavouriteAlbums(userLogin) – возвращает список id альбомов, добавленных пользователем.

Album Service (порт 8002)
Чтение альбомов (query getAlbums) – возвращает список всех альбомов с полями: id, name, artist, genre, year, description. Данные предварительно загружены в таблицу albums.

Review Service (порт 8004)
Чтение отзывов (query getReviewsByAlbum(albumId)) – возвращает отзывы для конкретного альбома: id, userLogin, rating, text, date.
Создание отзыва (mutation createReview(userLogin, albumId, rating, text)) – добавляет запись в таблицу reviews.




