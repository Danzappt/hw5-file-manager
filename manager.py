import os
import shutil
import stat
from pathlib import Path


class Manager:
    def __init__(self, root):
        root.mkdir(parents=True, exist_ok=True)
        self.root = root.resolve(strict=True)
        self.current = self.root

    @property
    def location(self):
        return "/" + "/".join(self.current.relative_to(self.root).parts)

    def item(self, name, folder=None):
        if not name or name in {".", ".."} or any(c in name for c in '/\\:*?"<>|') or name.endswith((" ", ".")):
            raise ValueError("Use a single file or folder name.")
        if any(ord(c) < 32 for c in name):
            raise ValueError("Invalid name.")
        stem = name.split(".")[0].upper()
        if stem in {"CON", "PRN", "AUX", "NUL", "CONIN$", "CONOUT$"} or (
            stem.startswith(("COM", "LPT")) and stem[3:] in tuple("123456789¹²³")
        ):
            raise ValueError("Reserved device name.")
        path = self.current / name
        if not path.resolve().is_relative_to(self.root):
            raise ValueError("Outside the workspace.")
        try:
            info = path.lstat()
        except FileNotFoundError:
            if folder is None:
                return path
            raise
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
            raise ValueError("Links are unavailable.")
        if folder is None:
            raise FileExistsError("Name already exists.")
        if folder and not stat.S_ISDIR(info.st_mode):
            raise ValueError("Expected a folder.")
        if not folder and (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1):
            raise ValueError("Expected a regular, unlinked file.")
        return path

    def contents(self):
        return ", ".join(sorted(p.name for p in self.current.iterdir())) or "(empty)"

    def new_folder(self, name):
        self.item(name).mkdir()

    def drop_folder(self, name):
        self.item(name, True).rmdir()

    def enter_folder(self, name):
        self.current = self.item(name, True)

    def up_folder(self):
        if self.current == self.root:
            raise ValueError("Already at the workspace root.")
        self.current = self.current.parent

    def new_file(self, name):
        self.item(name).touch(exist_ok=False)

    def write_file(self, name, text):
        self.item(name, False).write_text(text, encoding="utf-8")

    def read_file(self, name):
        return self.item(name, False).read_text(encoding="utf-8")

    def drop_file(self, name):
        self.item(name, False).unlink()

    def destination(self, name, folder):
        target = self.item(folder, True) / name
        if os.path.lexists(target):
            raise FileExistsError("Destination already exists.")
        return target

    def copy_file(self, name, folder):
        source = self.item(name, False)
        target = self.destination(name, folder)
        with source.open("rb") as reader, target.open("xb") as writer:
            shutil.copyfileobj(reader, writer)

    def move_file(self, name, folder):
        source = self.item(name, False)
        shutil.move(source, self.destination(name, folder))

    def rename_file(self, name, new_name):
        self.item(name, False).rename(self.item(new_name))
