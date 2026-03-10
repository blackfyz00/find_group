-- 1. Пользователи (если еще не созданы)
INSERT INTO users (username, email, password_hash) VALUES
('alice_test', 'alice@example.com', '$2b$12$WNaNd1PMXgH0XXs/9CDaGeldyAXnfKfKoN8T37WbVXLXlkuYOJzN2'),
('bob_test', 'bob@example.com', '$2b$12$WNaNd1PMXgH0XXs/9CDaGeldyAXnfKfKoN8T37WbVXLXlkuYOJzN2'),
('charlie_test', 'charlie@example.com', '$2b$12$WNaNd1PMXgH0XXs/9CDaGeldyAXnfKfKoN8T37WbVXLXlkuYOJzN2')
ON CONFLICT (username) 
DO UPDATE SET 
    password_hash = EXCLUDED.password_hash;

-- 2. Комнаты
INSERT INTO rooms (name, description, currency, goal_amount) VALUES
('Отпуск в Турции', 'Копим на лето 2024. Цель: 200 000 руб.', 'RUB', 200000),
('Новый ноутбук', 'Сбор на MacBook Pro для работы', 'RUB', 100000);
-- 3. Участники комнат (Связываем пользователей с комнатами)
-- Предположим, что ID комнат: 1 (Отпуск), 2 (Ноутбук)
-- ID пользователей: 1 (Alice), 2 (Bob), 3 (Charlie)

-- Комната 1: Alice и Bob
INSERT INTO room_members (room_id, user_id) VALUES (1, 1), (1, 2);

-- Комната 2: Только Alice
INSERT INTO room_members (room_id, user_id) VALUES (2, 1);

-- 4. Взносы (Только в комнату 1 для проверки суммы бюджета)
INSERT INTO contributions (room_id, user_id, amount, comment) VALUES
(1, 1, 5000.00, 'Первый взнос от Алисы'),
(1, 2, 7500.50, 'Взнос от Боба'),
(1, 1, 2000.00, 'Дополнительно от Алисы');
-- Итого в комнате 1 должно быть: 14500.50

-- 5. Сообщения (Переписка в комнате 1)
INSERT INTO messages (room_id, user_id, content) VALUES
(1, 1, 'Всем привет! Начали копить на отпуск?'),
(1, 2, 'Привет, Алиса! Да, я уже скинул первую часть.'),
(1, 1, 'Отлично, вижу поступление. Давайте цель держать!'),
(1, 2, 'А когда планируем лететь?');