"""Password hashing. The database never contains a real password."""

from pwdlib import PasswordHash

# Argon2 is slow on purpose, so that stolen hashes are expensive to guess.
hasher = PasswordHash.recommended()
# Checked when the email is unknown, so that login takes equally long and does not reveal
# which addresses have an account.
UNKNOWN_USER_HASH = hasher.hash("no user has this password")


def verify_password(password: str, password_hash: str | None) -> bool:
    matches = hasher.verify(password, password_hash or UNKNOWN_USER_HASH)
    return matches and password_hash is not None
