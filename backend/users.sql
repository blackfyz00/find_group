-- 1. Пользователи
-- Пароль для всех: "password123" (хэш bcrypt)
INSERT INTO users (username, email, password_hash) VALUES
('Алиса', 'alice@example.com', '$2b$12$WNaNd1PMXgH0XXs/9CDaGeldyAXnfKfKoN8T37WbVXLXlkuYOJzN2'),
('Иосиф Сталин', 'bob@example.com', '$2b$12$WNaNd1PMXgH0XXs/9CDaGeldyAXnfKfKoN8T37WbVXLXlkuYOJzN2'),
('агент Купер', 'cooper@example.com', '$2b$12$WNaNd1PMXgH0XXs/9CDaGeldyAXnfKfKoN8T37WbVXLXlkuYOJzN2'),
('Дайен', 'diana@example.com', '$2b$12$WNaNd1PMXgH0XXs/9CDaGeldyAXnfKfKoN8T37WbVXLXlkuYOJzN2'),
('Джей Ди Венс', 'test@example.com', '$2b$12$WNaNd1PMXgH0XXs/9CDaGeldyAXnfKfKoN8T37WbVXLXlkuYOJzN2')
ON CONFLICT (username) 
DO UPDATE SET 
    password_hash = EXCLUDED.password_hash;

-- 2. Комнаты
INSERT INTO rooms (name, description, currency, goal_amount, invite_code) VALUES
('Отпуск в Турции', 'Копим на лето 2024. Цель: 200 000 руб.', 'RUB', 200000, 'a1b2c3d4-e5f6-4a7b-8c9d-0e1f2a3b4c5d'),
('Новый ноутбук', 'Сбор на MacBook Pro для работы', 'RUB', 100000, 'b2c3d4e5-f6a7-4b8c-9d0e-1f2a3b4c5d6e');

-- 3. Участники комнат
-- Комната 1 (ID=1): Alice, Bob, Charlie, Diana
INSERT INTO room_members (room_id, user_id) VALUES (1, 1), (1, 2), (1, 3), (1, 4);

-- Комната 2 (ID=2): Alice, Eve
INSERT INTO room_members (room_id, user_id) VALUES (2, 1), (2, 5);

-- 4. Взносы (Обновленная структура с category и beneficiary_ids)

-- Взнос 1: Alice заплатила 5000 за себя и Боба (Еда)
INSERT INTO contributions (room_id, user_id, amount, category, comment, beneficiary_ids) VALUES
(1, 1, 5000.00, 'Еда', 'Ужин в ресторане', '[1, 2]');

-- Взнос 2: Bob заплатил 7500.50 только за себя (Транспорт)
INSERT INTO contributions (room_id, user_id, amount, category, comment, beneficiary_ids) VALUES
(1, 2, 7500.50, 'Транспорт', 'Такси до аэропорта', '[2]');

-- Взнос 3: Alice заплатила 2000 за себя (Жилье)
INSERT INTO contributions (room_id, user_id, amount, category, comment, beneficiary_ids) VALUES
(1, 1, 2000.00, 'Жилье', 'Бронь отеля', '[1]');

-- Взнос 4: Charlie заплатил 3000 за себя и Diana (Развлечения)
INSERT INTO contributions (room_id, user_id, amount, category, comment, beneficiary_ids) VALUES
(1, 3, 3000.00, 'Развлечения', 'Билеты на экскурсию', '[3, 4]');

-- Взнос 5: Diana заплатила 4500 за всех участников комнаты 1 (Еда)
INSERT INTO contributions (room_id, user_id, amount, category, comment, beneficiary_ids) VALUES
(1, 4, 4500.00, 'Еда', 'Продукты на всю компанию', '[1, 2, 3, 4]');

-- Итого в комнате 1: 22000.50
-- Alice внесла: 7000.00
-- Bob внес: 7500.50
-- Charlie внес: 3000.00
-- Diana внесла: 4500.00

-- Взнос 6: Eve заплатила 15000 за себя (Техника)
INSERT INTO contributions (room_id, user_id, amount, category, comment, beneficiary_ids) VALUES
(2, 5, 15000.00, 'Техника', 'Первоначальный взнос на ноутбук', '[5]');

-- Взнос 7: Alice заплатила 20000 за себя и Eve (Техника)
INSERT INTO contributions (room_id, user_id, amount, category, comment, beneficiary_ids) VALUES
(2, 1, 20000.00, 'Техника', 'Добавила на MacBook', '[1, 5]');

-- Итого в комнате 2: 35000.00
-- Alice внесла: 20000.00
-- Eve внесла: 15000.00

-- 5. Сообщения
INSERT INTO messages (room_id, user_id, content) VALUES
(1, 1, 'Всем привет! Начали копить на отпуск?'),
(1, 2, 'Привет, Алиса! Да, я уже скинул первую часть.'),
(1, 1, 'Отлично, вижу поступление. Давайте цель держать!'),
(1, 2, 'А когда планируем лететь?'),
(1, 3, 'Всем привет! Рад присоединиться к команде!'),
(1, 4, 'Привет всем! Давайте вместе накопим на отличный отдых!'),
(1, 3, 'Я тут посмотрел билеты на экскурсии - есть классные варианты'),
(1, 1, 'Супер, Charlie! Давай обсудим на следующей неделе'),
(2, 1, 'Eve, привет! Начинаем копить на MacBook?'),
(2, 5, 'Привет, Alice! Да, я уже внесла первую сумму'),
(2, 1, 'Отлично, я тоже добавила. Думаю, за пару месяцев справимся!');