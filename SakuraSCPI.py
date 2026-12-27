import os
import subprocess

import SakuraEditor as Editor


macro_path = Editor.ExpandParameter("$M")
main_path = os.path.join(os.path.dirname(macro_path), "main.py")

Editor.SelectAll()
Editor.Copy()

subprocess.run(
    ["python", main_path],
    check=True,
    creationflags=subprocess.CREATE_NEW_CONSOLE,
)
