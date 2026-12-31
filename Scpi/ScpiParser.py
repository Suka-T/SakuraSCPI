
class ScpiParser:
    def __init__(self, command):
        self.command = command
        self.phases = self._parse_command(command)

    def _parse_command(self, command):
        # コマンドをフェーズに分割するロジックを実装
        # ここでは単純にスペースで分割する例を示す
        # 例えば、"MEAS:VOLT?" というコマンドは ["MEAS:VOLT?"] のように1つのフェーズとして扱う
        return command.split()

    def get_phases(self):
        return self.phases

    def is_valid(self):
        # コマンドが有効かどうかを判定するロジックを実装
        # ここでは単純にフェーズが1つ以上あるかどうかで判定する例を示す
        return len(self.phases) > 0 and self.phases[0] != ""

    def is_query(self):
        # コマンドがクエリかどうかを判定するロジックを実装
        # ここでは単純にコマンドの末尾が '?' で終わるかどうかで判定する例を示す
        if self.is_valid():
            return self.phases[0].strip().endswith('?')
        return False

    def get_command(self, terminator="\n"):
        # Phaseを結合して元のコマンドを返す
        return ' '.join(self.phases).rstrip("\n\r") + terminator

# 文字列を解析して複数のScpiParserオブジェクトを返す関数
# ";"で区切られたコマンドを解析する
def create_scpi_parsers(command):
    commands = command.split(';')
    return [ScpiParser(cmd.strip()) for cmd in commands]