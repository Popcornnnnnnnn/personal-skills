"""Find literal phrases in curated personal notes. No persistent index."""
import argparse
from contextlib import ExitStack, contextmanager
import os
from pathlib import Path
import sqlite3
import stat
import sys

PROFILE = Path(".config/personal-skills/profiles/personal-memory")
FOLDERS = ("Portrait", "Memories", "Timeline")


@contextmanager
def checked(name, parent=None, *, directory=False, ancestor=False):
    """Read through the descriptor we verified. Reject links and shared files."""
    flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
    fd = os.open(name, flags | (os.O_DIRECTORY if directory else 0), dir_fd=parent)
    try:
        info = os.fstat(fd)
        if info.st_uid != os.getuid() or info.st_mode & (0o022 if ancestor else 0o077):
            raise PermissionError
        if not directory and (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1):
            raise PermissionError
        yield fd
    finally:
        os.close(fd)


def rows(home):
    with ExitStack() as stack:
        base = stack.enter_context(checked(home, directory=True, ancestor=True))
        for name in PROFILE.parts:
            base = stack.enter_context(checked(name, base, directory=True,
                                               ancestor=name != PROFILE.name))
        with checked("INDEX.md", base):
            pass
        entries = os.listdir(base)
        for name in ("About-Me.md", "Recently.md"):
            if name in entries:
                yield from lines(base, name, name)
        for folder in FOLDERS:
            if folder not in entries:
                continue
            with checked(folder, base, directory=True) as parent:
                for name in sorted(os.listdir(parent)):
                    if name.endswith(".md") and not name.startswith(".") and name.isprintable():
                        yield from lines(parent, name, f"{folder}/{name}")


def lines(parent, name, label):
    with checked(name, parent) as fd:
        with open(fd, encoding="utf-8", closefd=False) as stream:
            for number, line in enumerate(stream, 1):
                if line.strip():
                    yield label, number, line.strip()


def search(home, phrase):
    db = sqlite3.connect(":memory:")
    try:
        db.execute("PRAGMA temp_store=MEMORY")
        db.execute("CREATE VIRTUAL TABLE notes USING fts5(path UNINDEXED, line UNINDEXED, "
                   "body, tokenize='trigram')")
        db.executemany("INSERT INTO notes VALUES(?,?,?)", rows(home))
        if len(phrase) < 3:
            return db.execute("SELECT path,line FROM notes WHERE instr(lower(body), lower(?)) "
                              "ORDER BY rowid LIMIT 6", (phrase,)).fetchall()
        literal = '"' + phrase.replace('"', '""') + '"'
        return db.execute("SELECT path,line FROM notes WHERE notes MATCH ? "
                          "ORDER BY rank,rowid LIMIT 6", (literal,)).fetchall()
    finally:
        db.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--private-owner", required=True, action="store_true",
                        help="Confirm an authorized private conversation with the owner")
    parser.add_argument("phrase", help="Literal phrase in the curated notes")
    args = parser.parse_args()
    if not args.phrase.strip():
        parser.error("A non-empty phrase is required")
    try:
        hits = search(Path.home(), args.phrase.strip())
    except FileNotFoundError:
        sys.exit("Missing private profile or note.")
    except sqlite3.Error:
        sys.exit("Search failed. Check SQLite FTS5 trigram support.")
    except PermissionError:
        sys.exit("Check ownership, permissions and hard links.")
    except UnicodeError:
        sys.exit("Private notes must use UTF-8.")
    except OSError:
        sys.exit("Cannot open the private profile. Check for symbolic links or unreadable files.")
    for path, line in hits:
        print(f"{path}:{line}")
    if not hits:
        print("No curated matches.")


if __name__ == "__main__":
    main()
