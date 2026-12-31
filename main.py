# クリップボード内のSCPIスクリプトを接続先へ送信する。
# 先頭行に @SOCK とJSONを記述すると、接続設定を上書きできる。
# @PLACEHOLDER(<name>, value) は以降のSCPI行にある <name> を value に置換する。
# # で始まる行と @ で始まるその他の行は送信しない。

import json
import tkinter as tk
import traceback
from pathlib import Path

from Comm.SocketConnectionModel import SocketConnectionModel
from Scpi.CommandParser import CommandParser
from Scpi.ScpiParser import create_scpi_parsers

DEBUG = False

def _log(msg):
    print(msg, flush=True)

def proc():
    config_path = Path(__file__).resolve().with_name("config.json")
    with config_path.open(encoding="utf-8") as config_file:
        cfg = json.load(config_file)

    ConnectionModelClass = {
        "socket": SocketConnectionModel,
    }.get(cfg.get("connection", "socket"))

    _terminator = {
        "LF": "\n",
        "CR": "\r",
        "CRLF": "\r\n",
    }.get(cfg.get("terminator", "LF"))

    root = tk.Tk()
    root.withdraw()

    try:
        text = root.clipboard_get()
    finally:
        root.destroy()

    if not text:
        raise Exception("No Data in Clipboard")
        
    lines = text.splitlines()
    command_parser = CommandParser(cfg, _log)
    if lines and lines[0]:
        # 先頭行が @ で始まる場合は接続設定を上書きする
        command_parser.handle_directive_header(lines[0])

    with ConnectionModelClass(cfg) as comm:
        for line in lines:
            if line == "":
                continue
            
            stripped_line = line.strip()
            # 先頭#がある場合はコメントとして無視
            if stripped_line.startswith("#") or command_parser.handle_directive(stripped_line):
                continue

            line = command_parser.replace_placeholders(line)
            for scpi_parser in create_scpi_parsers(line):
                if scpi_parser.is_valid() == False:
                    continue
                send_comm = scpi_parser.get_command(terminator=_terminator)
                comm.send(send_comm.encode("utf-8"))
                _log("<< " + send_comm.rstrip("\n\r"))
    
                # 送信後にサーバーからの応答を受信
                if scpi_parser.is_query():
                    # ターミネーターが検出されるまで受信する
                    # 受信ループ
                    while True:
                        response = comm.receive()
                        if response:
                            _log(">> " + response.rstrip("\n\r"))
                        if response.endswith(_terminator):
                            break

    print("================================================================")
    print("Lines:", len(lines))

def main():
    try:
        proc()
    except Exception as e:
        print("Error:", e)
        if DEBUG:
            traceback.print_exc()
    print("")
    input("Press Enter to continue...")

if __name__ == "__main__":
    main()