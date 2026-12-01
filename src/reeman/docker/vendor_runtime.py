"""Rebuild the checked-in Linux runtime archives from the original Reeman root TAR."""

import argparse
import gzip
import hashlib
from pathlib import Path, PurePosixPath
import tarfile

REEMAN = "home/reeman/reeman_ws/install"
CARTOGRAPHER = "home/reeman/catkin_ws/install_isolated"
ROS = "opt/ros/noetic"
# Stage is an independent simulator. Keep it out of the Gazebo runtime.
ROS_STAGE_PATHS = (
    "bin/stage",
    "include/Stage-4.3",
    "lib/Stage-4.3",
    "lib/cmake/Stage",
    "lib/libstage.so",
    "lib/libstage.so.4.3.0",
    "lib/pkgconfig/stage.pc",
    "lib/pkgconfig/stage_ros.pc",
    "lib/stage_ros",
    "share/stage",
    "share/stage_ros",
)
MAPS = "home/reeman/data/maps"
MAP_NAMES = {
    "default.pgm", "default.yaml", "default.pbstream", "default.png", "default_thumb.png",
    "initPose.txt", "model.xml", "waypoint.yaml", "virtual.yaml",
    "navi_routes.json", "special_polygon", "auxiliary_line", "name.md",
}
COMPONENTS = ("reeman", "cartographer", "ros-noetic", "local-libraries", "map-default")
REQUIRED = {
    REEMAN + "/setup.bash",
    REEMAN + "/lib/libOpenNI2.so",
    REEMAN + "/lib/yoyo_robot_api/yoyo_robot_api",
    CARTOGRAPHER + "/setup.bash",
    CARTOGRAPHER + "/lib/cartographer_ros/cartographer_node",
    ROS + "/setup.bash",
    "usr/local/lib/libprotobuf.so.17",
    MAPS + "/default.pgm",
    MAPS + "/default.yaml",
}

def component(path):
    for prefix, name in ((REEMAN, "reeman"), (CARTOGRAPHER, "cartographer"),
                         (ROS, "ros-noetic")):
        if path.is_relative_to(prefix):
            if name == "ros-noetic" and any(
                path.is_relative_to(f"{ROS}/{stage_path}") for stage_path in ROS_STAGE_PATHS
            ):
                return None
            return name
    if path.parent == PurePosixPath("usr/local/lib") and path.name.startswith(
        ("libprotobuf.so.", "libgrpc.so.", "libgrpc++.so.")
    ):
        return "local-libraries"
    if path.parent == PurePosixPath(MAPS) and path.name in MAP_NAMES:
        return "map-default"
    return None

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    args.destination.mkdir(parents=True, exist_ok=True)
    manifest = []
    with tarfile.open(args.archive, "r:") as source:
        entries = {name: [] for name in COMPONENTS}
        pending = REQUIRED.copy()
        for member in source:
            path = PurePosixPath(member.name)
            name = component(path)
            if name is None:
                continue
            if path.is_absolute() or ".." in path.parts:
                raise ValueError(f"Unexpected runtime path: {member.name}")
            if not (member.isfile() or member.isdir() or member.issym() or member.islnk()):
                raise ValueError(f"Unsupported runtime entry: {member.name}")
            if member.islnk() and component(PurePosixPath(member.linkname)) != name:
                raise ValueError(f"Hard link outside runtime component: {member.name}")
            member.name = str(path)
            member.pax_headers.pop("path", None)
            if member.islnk():
                member.linkname = str(PurePosixPath(member.linkname))
                member.pax_headers.pop("linkpath", None)
            entries[name].append(member)
            pending.discard(str(path))
        if pending:
            raise ValueError("Missing runtime entries: " + ", ".join(sorted(pending)))
        for name, members in entries.items():
            archive = args.destination / (name + ".tar.gz")
            with archive.open("wb") as raw, gzip.GzipFile(
                filename="", fileobj=raw, mode="wb", compresslevel=6, mtime=0
            ) as compressed, tarfile.open(fileobj=compressed, mode="w|") as target:
                for member in members:
                    data = source.extractfile(member) if member.isfile() else None
                    target.addfile(member, data)
            with archive.open("rb") as compressed:
                digest = hashlib.file_digest(compressed, "sha256").hexdigest()
            manifest.append(f"{digest}  {archive.name}\n")
            print(f"{archive.name}: {len(members):,} entries, {archive.stat().st_size:,} bytes")
    (args.destination / "SHA256SUMS").write_text("".join(manifest), encoding="ascii", newline="\n")

if __name__ == "__main__":
    main()
