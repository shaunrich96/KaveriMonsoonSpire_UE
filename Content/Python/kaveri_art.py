"""Remembers which version of the pictures in Art/ this computer has imported.

Git keeps the pictures and not Unreal's own copies of them, so every computer imports them once,
and again after the art changes. init_unreal.py does that when the project opens.
"""
import hashlib
import os
import unreal

PROJECT = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
ART = os.path.join(PROJECT, 'Art')
CONTENT = os.path.join(PROJECT, 'Content')

# Import script: what it reads besides itself, and the folders in Content it fills
IMPORTS = {
    'Kaveri/import_to_unreal.py': (
        ['Kaveri/Kaveri_Sheet.png', 'Kaveri/Kaveri_Sheet.paper2dsprites', 'Kaveri/Kaveri_Animations.json'],
        ['Kaveri']),
    'import_to_unreal.py': (
        ['Level', 'Enemies', 'Bosses', 'Weapons', 'UI'],
        ['Level', 'Enemies', 'Bosses', 'Weapons', 'UI']),
}


def _files(source):
    """A file, or the sheets and animation lists directly in a folder."""
    path = os.path.join(ART, source)
    if os.path.isfile(path):
        return [path]
    return [os.path.join(path, n) for n in sorted(os.listdir(path))
            if n.endswith(('_Sheet.png', '.paper2dsprites', '.json'))]


def _version(script):
    digest = hashlib.sha256()
    for source in [script] + IMPORTS[script][0]:
        for path in _files(source):
            with open(path, 'rb') as f:
                digest.update(f.read())
    return digest.hexdigest()


def _stamps(script):
    # Beside the imported art, so that deleting the art also forgets it
    return [os.path.join(CONTENT, folder, '.imported') for folder in IMPORTS[script][1]]


def needs_import(script):
    version = _version(script)
    for stamp in _stamps(script):
        if not os.path.isfile(stamp):
            return True
        with open(stamp) as f:
            if f.read() != version:
                return True
    return False


def mark_imported(script):
    version = _version(script)
    for stamp in _stamps(script):
        with open(stamp, 'w') as f:
            f.write(version)
