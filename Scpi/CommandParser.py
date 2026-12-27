import json
import re
from abc import ABC, abstractmethod


class CommandBase(ABC):
    def __init__(self, config, log):
        self.config = config
        self.log = log

    @abstractmethod
    def matches(self, line):
        pass

    @abstractmethod
    def execute(self, line):
        pass


class CommandSocket(CommandBase):
    def matches(self, line):
        return line.startswith("@SOCK")

    def execute(self, line):
        try:
            self.config["connection"] = "socket"
            socket_config = self.config.get("socket", {})
            json_str = line.strip()[5:]
            self.log("@@ " + json_str)
            overrides = json.loads(json_str)
            if not isinstance(overrides, dict):
                raise ValueError("@SOCK must be followed by a JSON object")

            for key, value in overrides.items():
                if isinstance(value, dict) and isinstance(socket_config.get(key), dict):
                    socket_config[key].update(value)
                else:
                    socket_config[key] = value
            self.config["socket"] = socket_config
        except (json.JSONDecodeError, ValueError) as e:
            raise Exception("Invalid Socket Config: " + str(e)) from e


class CommandPlaceholder(CommandBase):
    DIRECTIVE = re.compile(
        r"@PLACEHOLDER\(\s*<([A-Za-z_]\w*)>\s*,\s*([^()]*)\)"
    )
    REFERENCE = re.compile(r"<([A-Za-z_]\w*)>")

    def matches(self, line):
        return line.startswith("@PLACEHOLDER")

    def execute(self, line):
        match = self.DIRECTIVE.fullmatch(line.strip())
        if not match:
            raise ValueError("Invalid placeholder directive: " + line)

        name, value = match.groups()
        value = value.strip()
        if not value:
            raise ValueError("Placeholder value cannot be empty")

        self.config["placeholder"][name] = value
        self.log(f"@@ {name} = {value}")

    def replace(self, command):
        placeholders = self.config["placeholder"]

        def replace_reference(match):
            name = match.group(1)
            if name not in placeholders:
                raise ValueError("Undefined placeholder: " + name)
            return placeholders[name]

        return self.REFERENCE.sub(replace_reference, command)


class CommandBlank(CommandBase):
    def matches(self, line):
        return line.startswith("@BLANK")

    def execute(self, line):
        if not self.matches(line):
            raise ValueError("Not a blank command: " + line)
        self.log("")


class CommandParser:
    def __init__(self, config, log):
        self.socket_command = CommandSocket(config, log)
        self.placeholder_command = CommandPlaceholder(config, log)
        self.commands = [
            self.placeholder_command,
            CommandBlank(config, log),
        ]

    def handle_directive_header(self, line):
        if self.socket_command.matches(line):
            self.socket_command.execute(line)

    def handle_directive(self, line):
        for command in self.commands:
            if command.matches(line):
                command.execute(line)
                return True

        return line.startswith("@")

    def replace_placeholders(self, command):
        return self.placeholder_command.replace(command)
