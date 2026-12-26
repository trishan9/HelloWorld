import uuid


def new_id():
    return str(uuid.uuid7())


def created_ms(text):
    value = uuid.UUID(text)
    if value.version != 7:
        raise ValueError("not a version 7 UUID")
    return value.time
