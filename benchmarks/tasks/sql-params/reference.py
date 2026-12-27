def sql(template):
    query, params = "", []
    for part in template:
        if isinstance(part, str):
            query += part
        elif part.format_spec == "name":
            if not str(part.value).isidentifier():
                raise ValueError(f"bad name {part.value!r}")
            query += part.value
        elif part.format_spec:
            raise ValueError(f"unknown format {part.format_spec!r}")
        else:
            query += "?"
            params.append(part.value)
    return query, params
