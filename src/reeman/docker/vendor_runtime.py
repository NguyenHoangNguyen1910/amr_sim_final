"""Install the selected Reeman runtime files with their original Linux modes."""

import argparse
import hashlib
from pathlib import Path, PurePosixPath


def install_runtime(source, destination, manifest):
    with manifest.open(encoding="ascii") as entries:
        for line in entries:
            mode, checksum, name = line.rstrip("\n").split(" ", maxsplit=2)
            relative = PurePosixPath(name)
            if not relative.parts or relative.is_absolute() or ".." in relative.parts:
                raise ValueError(f"Invalid runtime path: {name}")
            target = destination / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            digest = hashlib.sha256()
            with (source / relative).open("rb") as original, target.open("wb") as output:
                for block in iter(lambda: original.read(128 * 1024), b""):
                    digest.update(block)
                    output.write(block)
            if digest.hexdigest() != checksum:
                raise ValueError(f"Runtime checksum mismatch: {name}")
            target.chmod(int(mode, 8))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()
    install_runtime(args.source, args.destination, args.manifest)


if __name__ == "__main__":
    main()
