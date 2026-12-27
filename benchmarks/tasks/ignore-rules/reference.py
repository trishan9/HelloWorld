import glob
import re


class Ignore:
    def __init__(self, patterns):
        self.rules = []
        for pattern in patterns:
            if not pattern.strip() or pattern.startswith("#"):
                continue
            ignore = not pattern.startswith("!")
            pattern = pattern.removeprefix("!")
            if pattern.endswith("/"):
                pattern += "**"
            regex = glob.translate(pattern, recursive=True, include_hidden=True, seps="/")
            folder = pattern[:-2] if pattern.endswith("/**") else None
            self.rules.append((re.compile(regex), folder, ignore))

    def ignored(self, path):
        result = False
        for regex, folder, ignore in self.rules:
            if regex.match(path) and path + "/" != folder and path != folder:
                result = ignore
        return result
