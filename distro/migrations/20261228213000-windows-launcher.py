"""Give an installed Windows its SUPER+Space launcher, pointing at the Windows window.
Installs made before the launcher existed get one; the copy Eitr generated earlier
(which opened the desktop directly) is replaced; a hidden or hand-edited entry is kept."""
from eitr_windows.config import is_installed, launcher_path, show_launcher

GENERATED_EXEC = "Exec=eitr-windows desktop"

path = launcher_path()
if path.is_file():
    lines = path.read_text(encoding="utf-8").splitlines()
    if GENERATED_EXEC in lines and not any(line.strip().lower() == "hidden=true" for line in lines):
        show_launcher(True)
elif is_installed():
    show_launcher(True)
