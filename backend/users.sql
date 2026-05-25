-- 1. Пользователи
-- Пароль для всех: "password123" (хэш bcrypt)
INSERT INTO users (username, email, password_hash) VALUES
('alice_test', 'alice@example.com', '$2b$12$WNaNd1PMXgH0XXs/9CDaGeldyAXnfKfKoN8T37WbVXLXlkuYOJzN2'),
('bob_test', 'bob@example.com', '$2b$12$WNaNd1PMXgH0XXs/9CDaGeldyAXnfKfKoN8T37WbVXLXlkuYOJzN2'),
('charlie_test', 'charlie@example.com', '$2b$12$WNaNd1PMXgH0XXs/9CDaGeldyAXnfKfKoN8T37WbVXLXlkuYOJzN2')
ON CONFLICT (username) 
DO UPDATE SET 
    password_hash = EXCLUDED.password_hash;

-- 2. Комнаты
INSERT INTO rooms (name, description, currency, goal_amount, invite_code) VALUES
('Отпуск в Турции', 'Копим на лето 2024. Цель: 200 000 руб.', 'RUB', 200000, 'a1b2c3d4-e5f6-4a7b-8c9d-0e1f2a3b4c5d'),
('Новый ноутбук', 'Сбор на MacBook Pro для работы', 'RUB', 100000, 'b2c3d4e5-f6a7-4b8c-9d0e-1f2a3b4c5d6e');

-- 3. Участники комнат
-- Комната 1 (ID=1): Alice (ID=1) и Bob (ID=2)
INSERT INTO room_members (room_id, user_id) VALUES (1, 1), (1, 2);

-- Комната 2 (ID=2): Только Alice (ID=1)
INSERT INTO room_members (room_id, user_id) VALUES (2, 1);

-- 4. Взносы (Обновленная структура с category и beneficiary_ids)
-- Внимание: beneficiary_ids хранится как JSON-массив текстом '[1, 2]'

-- Взнос 1: Alice заплатила 5000 за себя и Боба (Еда)
INSERT INTO contributions (room_id, user_id, amount, category, comment, beneficiary_ids) VALUES
(1, 1, 5000.00, 'Еда', 'Ужин в ресторане', '[1, 2]');

-- Взнос 2: Bob заплатил 7500.50 только за себя (Транспорт)
INSERT INTO contributions (room_id, user_id, amount, category, comment, beneficiary_ids) VALUES
(1, 2, 7500.50, 'Транспорт', 'Такси до аэропорта', '[2]');

-- Взнос 3: Alice заплатила 2000 за себя (Жилье)
INSERT INTO contributions (room_id, user_id, amount, category, comment, beneficiary_ids) VALUES
(1, 1, 2000.00, 'Жилье', 'Бронь отеля', '[1]');

-- Итого в комнате 1: 14500.50
-- Alice внесла: 7000.00
-- Bob внес: 7500.50

-- 5. Сообщения
INSERT INTO messages (room_id, user_id, content) VALUES
(1, 1, 'Всем привет! Начали копить на отпуск?'),
(1, 2, 'Привет, Алиса! Да, я уже скинул первую часть.'),
(1, 1, 'Отлично, вижу поступление. Давайте цель держать!'),
(1, 2, 'А когда планируем лететь?');