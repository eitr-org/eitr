"""Point Eitr's generated Windows launcher at the Windows window instead of the desktop.
Only the copy Eitr made at setup is replaced; a hidden or hand-edited entry is kept."""
from eitr_windows.config import launcher_path, show_launcher

GENERATED_EXEC = "Exec=eitr-windows desktop"

path = launcher_path()
if path.is_file():
    lines = path.read_text(encoding="utf-8").splitlines()
    if GENERATED_EXEC in lines and not any(line.strip().lower() == "hidden=true" for line in lines):
        show_launcher(True)
