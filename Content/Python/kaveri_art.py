"""Remembers which version of the pictures and sounds in Art/ this computer has imported.

Git keeps them and not Unreal's own copies of them, so every computer imports them once,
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
        ['Level', 'Weather', 'Enemies', 'Bosses', 'Weapons', 'UI'],
        ['Level', 'Weather', 'Enemies', 'Bosses', 'Weapons', 'UI']),
    'Sound/import_to_unreal.py': (
        ['Sound/Effects', 'Sound/Music'],
        ['Sound']),
}


def _files(source):
    """A file, or the sheets, animation lists and sounds directly in a folder."""
    path = os.path.join(ART, source)
    if os.path.isfile(path):
        return [path]
    return [os.path.join(path, n) for n in sorted(os.listdir(path))
            if n.endswith(('_Sheet.png', '.paper2dsprites', '.json', '.wav', '.ogg'))]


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


def update_sprites(sheet, folder):
    """Puts the sprites in their places on the sheet at their size, and adds the ones that are new. `sheet` is what its .paper2dsprites file says."""
    library = unreal.EditorAssetLibrary
    frames, whole = sheet['frames'], sheet['meta']['size']
    known = [n for n in frames if library.does_asset_exist(folder + '/' + n)]
    tight = sheet['meta'].get('tight')      # each frame is cut to its outline already, so Unreal need not search the picture for it
    if tight:
        box = unreal.SpriteGeometryCollection()
        box.set_editor_property('geometry_type', unreal.SpritePolygonMode.SOURCE_BOUNDING_BOX)
    texture = library.load_asset('%s/Textures/%s' % (os.path.dirname(folder), os.path.splitext(sheet['meta']['image'])[0]))
    for name, frame in frames.items():
        path = folder + '/' + name
        if name not in known:
            library.duplicate_asset(folder + '/' + known[0], path)
        sprite = library.load_asset(path)
        if tight:
            for geometry in ('render_geometry', 'collision_geometry'):
                sprite.set_editor_property(geometry, box, unreal.PropertyAccessChangeNotifyMode.NEVER)
        at, trim, size, pivot = frame['frame'], frame['spriteSourceSize'], frame['sourceSize'], frame['pivot']
        for key, value in (
                ('source_texture', texture),        # it may have been on another sheet
                ('source_texture_dimension', unreal.Vector2D(whole['w'], whole['h'])),
                ('source_uv', unreal.Vector2D(at['x'], at['y'])),
                ('source_dimension', unreal.Vector2D(at['w'], at['h'])),
                ('trimmed_in_source_image', frame['trimmed']),
                ('origin_in_source_image_before_trimming', unreal.Vector2D(trim['x'], trim['y'])),
                ('source_image_dimension_before_trimming', unreal.Vector2D(size['w'], size['h'])),
                ('pixels_per_unreal_unit', sheet['meta'].get('pixels_per_unit', 1.0)),
                ('pivot_mode', unreal.SpritePivotMode.CUSTOM)):
            sprite.set_editor_property(key, value, unreal.PropertyAccessChangeNotifyMode.NEVER)
        # the last one makes Unreal rebuild the sprite
        sprite.set_editor_property('custom_pivot_point', unreal.Vector2D(
            at['x'] - trim['x'] + size['w'] * pivot['x'], at['y'] - trim['y'] + size['h'] * pivot['y']))
