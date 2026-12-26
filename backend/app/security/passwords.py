"""Password hashing. The database never contains a real password."""

from threading import BoundedSemaphore

from pwdlib import PasswordHash
from pwdlib.hashers.argon2 import Argon2Hasher

# Argon2 is slow on purpose, so that stolen hashes are expensive to guess.
# These are the settings that OWASP recommends when memory is limited.
hasher = PasswordHash((Argon2Hasher(time_cost=2, memory_cost=19 * 1024, parallelism=1),))
# Many logins at once must not use up the memory of a small server.
hashing_slots = BoundedSemaphore(2)
# Checked when the email is unknown, so that login takes equally long and does not reveal
# which addresses have an account.
UNKNOWN_USER_HASH = hasher.hash("no user has this password")


def hash_password(password: str) -> str:
    with hashing_slots:
        return hasher.hash(password)


def verify_password(password: str, password_hash: str | None) -> bool:
    with hashing_slots:
        matches = hasher.verify(password, password_hash or UNKNOWN_USER_HASH)
    return matches and password_hash is not None
