from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt_sha256"], deprecated="auto")

password = "a" * 200

hashed = pwd_context.hash(password)
print("HASH:", hashed)

print("VERIFY:", pwd_context.verify(password, hashed))