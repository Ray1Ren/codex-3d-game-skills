#!/usr/bin/env python3
"""Package a conventional self-contained Unity Web build, never its source project."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import tempfile
import zipfile


def package(web, output, includes=(), overwrite=False):
    web = Path(web).resolve()
    output = Path(output).resolve()
    if not web.is_dir() or not (web / 'index.html').is_file():
        raise ValueError('Build directory must contain index.html at its root')
    if not (web / 'Build').is_dir():
        raise ValueError('Expected a Unity Build directory; inspect custom layouts manually')
    if output.is_relative_to(web):
        raise ValueError('Write the ZIP outside the build directory')
    if output.exists() and not overwrite:
        raise ValueError('Output already exists; use --overwrite to replace it')
    selected = [web / 'index.html']
    for name in ('Build', 'StreamingAssets', 'TemplateData', *includes):
        relative = Path(name)
        if relative.is_absolute() or '..' in relative.parts:
            raise ValueError('Included paths must be relative and remain inside the build')
        path = web / relative
        if not path.exists():
            if name in includes:
                raise ValueError('Explicitly included path does not exist: ' + name)
            continue
        selected.extend(path.rglob('*') if path.is_dir() else [path])
    files = {}
    forbidden = {'Assets', 'Library', 'ProjectSettings', 'Packages', 'UserSettings', '.git'}
    for path in selected:
        if path.is_symlink():
            raise ValueError('Symlinks require manual dependency review: ' + str(path))
        if not path.is_file():
            continue
        if not path.resolve().is_relative_to(web):
            raise ValueError('File escapes build directory')
        relative = path.relative_to(web)
        if any(part in forbidden or part.startswith('.') for part in relative.parts):
            raise ValueError('Source/configuration/hidden path requires manual review: ' + str(relative))
        if path.suffix.lower() in {'.cs', '.csproj', '.sln', '.pfx', '.pem', '.key'}:
            raise ValueError('Source or credential file is not a playable dependency: ' + str(relative))
        files[relative.as_posix()] = path
    if not any(name.endswith(('.wasm', '.wasm.br', '.wasm.gz', '.wasm.unityweb')) for name in files):
        raise ValueError('No WebAssembly file found; verify build completeness')
    output.parent.mkdir(parents=True, exist_ok=True)
    handle, temporary = tempfile.mkstemp(prefix=output.name + '.', suffix='.tmp', dir=output.parent)
    os.close(handle)
    try:
        with zipfile.ZipFile(temporary, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
            for name, path in sorted(files.items()):
                archive.write(path, name)
        with zipfile.ZipFile(temporary) as archive:
            if archive.testzip() is not None:
                raise ValueError('ZIP integrity verification failed')
        os.replace(temporary, output)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)
    return {'archive': str(output), 'sha256': hashlib.sha256(output.read_bytes()).hexdigest(),
            'archiveBytes': output.stat().st_size,
            'uncompressedPlayableBytes': sum(p.stat().st_size for p in files.values()),
            'files': sorted(files), 'published': False,
            'dependencyReview': 'Conventional Unity folders only; check custom root files and external URLs separately'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build_directory')
    parser.add_argument('--output', required=True)
    parser.add_argument('--include', action='append', default=[], help='Additional relative runtime file/directory')
    parser.add_argument('--overwrite', action='store_true')
    args = parser.parse_args()
    try:
        result = package(args.build_directory, args.output, args.include, args.overwrite)
    except (ValueError, OSError, zipfile.BadZipFile) as error:
        parser.exit(2, str(error) + '\n')
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
