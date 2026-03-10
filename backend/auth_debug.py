from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# ('alice_test', 'alice@example.com', '$2b$12$/ZaihnhXrxdJn46CBwYYt.qfCeNucGHYQ/KQyJh4AX2pb0f/Bnaj6'),
password = "hello"
hashed = pwd_context.hash(password)

print(f"Password: {password}")
print(f"Hash: {hashed}")