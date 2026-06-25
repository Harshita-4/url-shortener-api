import hashlib


def generate_short_code(url: str) -> str:
    # we use MD5 hashing to generate a unique code for each URL
    # MD5 always gives the same output for the same input
    # we only take the first 6 characters to keep it short
    hash_value = hashlib.md5(url.encode()).hexdigest()
    return hash_value[:6]