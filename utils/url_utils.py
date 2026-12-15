from urllib.parse import urlsplit


def is_safe_http_url(value):
    if not isinstance(value, str) or not value:
        return False

    if any(
        char.isspace() or ord(char) < 32 or ord(char) == 127
        for char in value
    ):
        return False

    if "\\" in value:
        return False

    try:
        parsed_url = urlsplit(value)

        return (
            parsed_url.scheme in ("http", "https")
            and bool(parsed_url.hostname)
            and parsed_url.username is None
            and parsed_url.password is None
        )

    except ValueError:
        return False