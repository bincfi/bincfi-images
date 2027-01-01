# SPDX-License-Identifier: BSD-2-Clause
"""Create the corresponding source archive from reviewed release inputs."""

import re
import subprocess
import sys
import tarfile
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from lib.candidate import sha

ROOT = Path("images/nginx/distribution")
EXTRA = {
    "binCFI.tar.gz": (
        "3b47479418010cdb1d55c31e66205d38e99314ddbfb07b079836875c0a6dd961",
        "https://codeload.github.com/bincfi/binCFI/tar.gz/961f5147c72a94ba83c7a69b3c4b6d18b0837a82",
    ),
    "docker-nginx.tar.gz": (
        "10f5d1307afc8645caa52c1913f12864b0cc9013da4c97cc4b0f6c0974bc0020",
        "https://codeload.github.com/nginx/docker-nginx/tar.gz/0f97ccfcfb9b2c1947583e741d33ee2535953ffa",
    ),
}


def inputs():
    expected = {
        tuple(row.split()[2:]) for row in (ROOT / "packages").read_text().splitlines()
    }
    files = {}
    descriptors = set()
    for row in (ROOT / "sources.tsv").read_text().splitlines():
        package, version, digest, size, url = row.split("\t")
        name = url.split("/")[-1]
        path = Path("packages", package, name)
        if (
            (package, version) not in expected
            or path in files
            or ".." in path.parts
            or not url.startswith(
                ("https://deb.debian.org/", "https://nginx.org/packages/")
            )
        ):
            raise ValueError(row)
        if name.endswith(".dsc"):
            descriptors.add((package, version))
        files[path] = (digest, url)
    if expected != descriptors:
        raise ValueError("incomplete source inventory")
    files.update({Path(name): spec for name, spec in EXTRA.items()})
    return files


def check_descriptors(files):
    covered = set()
    for path in files:
        if path.suffix != ".dsc":
            continue
        section = path.read_text().split("Checksums-Sha256:\n")[1].split("\nFiles:")[0]
        for digest, size, name in re.findall(
            r"^ ([0-9a-f]{64}) +(\d+) +(\S+)$", section, re.M
        ):
            part = path.parent / name
            if files[part] != digest or part.stat().st_size != int(size):
                raise ValueError(name)
            covered.add(part)
    if covered != {p for p in files if p.suffix != ".dsc"}:
        raise ValueError("archive files do not match source descriptors")


def bundle(cache, output):
    def fetch(entry):
        path, (digest, url) = entry
        file = cache / path
        if not file.exists():
            file.parent.mkdir(exist_ok=True, parents=True)
            subprocess.run(
                [
                    "curl",
                    "-fsSL",
                    "--retry",
                    "3",
                    "--max-time",
                    "300",
                    url,
                    "-o",
                    str(file),
                ],
                check=True,
            )
        if sha(file) != digest:
            raise ValueError("source checksum mismatch " + str(file))
        return path, file

    with ThreadPoolExecutor(6) as pool:
        files = dict(pool.map(fetch, inputs().items()))
    check_descriptors(
        {file: sha(file) for path, file in files.items() if path.parts[0] == "packages"}
    )
    files.update(
        {
            Path("packages.txt"): ROOT / "packages",
            Path("sources.tsv"): ROOT / "sources.tsv",
            Path("README.md"): ROOT / "README.md",
        }
    )
    files.update(
        {path.relative_to(ROOT): path for path in (ROOT / "notices").iterdir()}
    )
    with tempfile.TemporaryDirectory() as tmp:
        recipe = Path(tmp, "bincfi-images.tar.gz")
        subprocess.run(
            [
                "git",
                "archive",
                "--prefix=bincfi-images/",
                "--format=tar.gz",
                "-o",
                str(recipe),
                "HEAD",
            ],
            check=True,
        )
        files[Path(recipe.name)] = recipe
        hashes = Path(tmp, "SHA256SUMS")
        hashes.write_text(
            "".join(f"{sha(file)}  {name}\n" for name, file in sorted(files.items()))
        )
        files[Path(hashes.name)] = hashes
        with tarfile.open(output, "w") as archive:
            for name, file in sorted(files.items()):
                entry = tarfile.TarInfo("nginx-sources/" + str(name))
                entry.size = file.stat().st_size
                with file.open("rb") as stream:
                    archive.addfile(entry, stream)
    print(sha(output), output.name)


if __name__ == "__main__":
    bundle(Path(sys.argv[1]), Path(sys.argv[2]))
