import json
import shlex
from pathlib import Path

from manager import Manager


def main():
    settings = Path(__file__).with_name("settings.json")
    root = Path(json.loads(settings.read_text(encoding="utf-8"))["root"]).expanduser()
    if not root.is_absolute():
        raise ValueError("Set an absolute workspace path in settings.json.")
    manager = Manager(root)
    commands = {
        "box-new NAME": manager.new_folder, "box-drop NAME": manager.drop_folder,
        "box-in NAME": manager.enter_folder, "box-up": manager.up_folder,
        "page-new NAME": manager.new_file, "page-write NAME TEXT": manager.write_file,
        "page-read NAME": manager.read_file, "page-drop NAME": manager.drop_file,
        "page-copy NAME FOLDER": manager.copy_file, "page-move NAME FOLDER": manager.move_file,
        "page-rename NAME NEW_NAME": manager.rename_file, "box-list": manager.contents,
    }
    actions = {usage.split()[0]: (usage, action) for usage, action in commands.items()}
    print("File Manager | lab-help for commands")
    while True:
        try:
            parts = shlex.split(input(f"{manager.location} > "))
            if not parts:
                continue
            if parts == ["lab-quit"]:
                return
            if parts == ["lab-help"]:
                print("\n".join([*commands, "lab-help", "lab-quit"]))
                continue
            if parts[0] not in actions:
                raise ValueError("Unknown command. Use lab-help.")
            usage, action = actions[parts[0]]
            if len(parts) != len(usage.split()):
                raise ValueError("Usage: " + usage)
            result = action(*parts[1:])
            print("OK" if result is None else result)
        except (EOFError, KeyboardInterrupt):
            print()
            return
        except (OSError, ValueError, RuntimeError) as error:
            print("Error:", error.strerror if isinstance(error, OSError) and error.strerror else str(error))


if __name__ == "__main__":
    main()
