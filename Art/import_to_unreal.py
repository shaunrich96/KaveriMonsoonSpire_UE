"""Imports the enemies, the bosses, the temple, Kaveri's weapons, the pickups and the on-screen display into Unreal and builds their flipbooks.

Runs by itself when the project opens and the art is new, see Content/Python/init_unreal.py.
By hand: Tools > Execute Python Script, then pick this file.
Kaveri has her own script, Art/Kaveri/import_to_unreal.py.
"""
import json
import os
import unreal
import kaveri_art

HERE = os.path.dirname(os.path.abspath(__file__))
EAL = unreal.EditorAssetLibrary
TOOLS = unreal.AssetToolsHelpers.get_asset_tools()


def import_file(path, folder):
    task = unreal.AssetImportTask()
    task.set_editor_property('filename', path)
    task.set_editor_property('destination_path', folder)
    task.set_editor_property('automated', True)
    task.set_editor_property('replace_existing', True)
    task.set_editor_property('save', True)
    TOOLS.import_asset_tasks([task])


def update_sprites(sheet, folder):
    """Moves the sprites to their new places on the sheet, and adds the ones that are new."""
    frames, whole = sheet['frames'], sheet['meta']['size']
    known = [n for n in frames if EAL.does_asset_exist(folder + '/' + n)]
    for name, frame in frames.items():
        path = folder + '/' + name
        if name not in known:
            EAL.duplicate_asset(folder + '/' + known[0], path)
        sprite = EAL.load_asset(path)
        at, trim, size, pivot = frame['frame'], frame['spriteSourceSize'], frame['sourceSize'], frame['pivot']
        for key, value in (
                ('source_texture_dimension', unreal.Vector2D(whole['w'], whole['h'])),
                ('source_uv', unreal.Vector2D(at['x'], at['y'])),
                ('source_dimension', unreal.Vector2D(at['w'], at['h'])),
                ('trimmed_in_source_image', frame['trimmed']),
                ('origin_in_source_image_before_trimming', unreal.Vector2D(trim['x'], trim['y'])),
                ('source_image_dimension_before_trimming', unreal.Vector2D(size['w'], size['h'])),
                ('pivot_mode', unreal.SpritePivotMode.CUSTOM)):
            sprite.set_editor_property(key, value, unreal.PropertyAccessChangeNotifyMode.NEVER)
        # the last one makes Unreal rebuild the sprite
        sprite.set_editor_property('custom_pivot_point', unreal.Vector2D(
            at['x'] - trim['x'] + size['w'] * pivot['x'], at['y'] - trim['y'] + size['h'] * pivot['y']))


def import_sheet(sheet, root):
    """Imports one sheet, and returns its sprites by name."""
    path = os.path.join(HERE, sheet)
    picture = os.path.splitext(path)[0] + '.png'
    info = json.load(open(path))
    wanted = info['frames']
    if EAL.does_asset_exist(root + '/' + os.path.basename(picture)[:-4]):
        # Unreal's sheet importer refuses a sheet it has seen before, so the picture and its sprites are updated here
        import_file(picture, root + '/Textures')
        update_sprites(info, root + '/Frames')
    else:
        import_file(path, root)

    found = {}
    for asset_path in EAL.list_assets(root, recursive=True, include_folder=False):
        asset = EAL.load_asset(asset_path)
        if isinstance(asset, unreal.Texture2D):     # no compression or mipmaps, like Kaveri
            asset.set_editor_property('filter', unreal.TextureFilter.TF_BILINEAR)
            asset.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_EDITOR_ICON)
            asset.set_editor_property('mip_gen_settings', unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
            EAL.save_loaded_asset(asset)
        elif isinstance(asset, unreal.PaperSprite) and asset.get_name() in wanted:
            asset.set_editor_property('pixels_per_unreal_unit', 1.0)
            EAL.save_loaded_asset(asset)
            found[asset.get_name()] = asset
    missing = [n for n in wanted if n not in found]
    if missing:
        raise RuntimeError('%d of %d sprites in %s were not imported, first: %s' % (len(missing), len(wanted), sheet, missing[0]))
    return found


def flipbook(folder, name, sprites, fps):
    path = folder + '/' + name
    book = EAL.load_asset(path) if EAL.does_asset_exist(path) else None
    if book is None:
        book = TOOLS.create_asset(name, folder, unreal.PaperFlipbook, unreal.PaperFlipbookFactory())
    keys = []
    for sprite in sprites:
        key = unreal.PaperFlipbookKeyFrame()
        key.set_editor_property('sprite', sprite)
        key.set_editor_property('frame_run', 1)
        keys.append(key)
    book.set_editor_property('frames_per_second', fps)
    book.set_editor_property('key_frames', keys)
    EAL.save_loaded_asset(book)


def main():
    # The temple is the base; the other regions have a folder of their own in it
    sprites = len(import_sheet('Level/Temple_Sheet.paper2dsprites', '/Game/Level'))
    sprites += len(import_sheet('Level/TempleTraps_Sheet.paper2dsprites', '/Game/Level'))
    for name in sorted(os.listdir(os.path.join(HERE, 'Level'))):
        region = name.split('_Sheet.')[0]
        if name.endswith('_Sheet.paper2dsprites') and not region.startswith('Temple'):
            sprites += len(import_sheet('Level/' + name, '/Game/Level/' + region))
    books = 0
    for folder, animations in (('Enemies', 'Enemy_Animations.json'), ('Bosses', 'Boss_Animations.json')):
        characters = json.load(open(os.path.join(HERE, folder, animations)))
        for name, info in characters.items():
            found = import_sheet('%s/%s_Sheet.paper2dsprites' % (folder, name), '/Game/%s/%s' % (folder, name))
            sprites += len(found)
            for anim, a in info['animations'].items():
                frames = [found['%s_%s_%02d' % (name, anim, i)] for i in range(a['frames'])]
                flipbook('/Game/%s/Flipbooks' % folder, 'FB_%s_%s' % (name, anim), frames, a['fps'])
                books += 1

    weapons = json.load(open(os.path.join(HERE, 'Weapons', 'Arsenal_Animations.json')))
    for weapon, animations in weapons.items():
        found = import_sheet('Weapons/%s_Sheet.paper2dsprites' % weapon, '/Game/Weapons/' + weapon)
        sprites += len(found)
        for name, a in animations.items():
            frames = [found['Arsenal_%s_%02d' % (name, i)] for i in range(a['frames'])]
            flipbook('/Game/Weapons/Flipbooks', 'FB_Arsenal_' + name, frames, a['fps'])
            books += 1

    sprites += len(import_sheet('UI/UI_Sheet.paper2dsprites', '/Game/UI/Screen'))
    found = import_sheet('UI/Pickup_Sheet.paper2dsprites', '/Game/UI/Pickups')
    sprites += len(found)
    for name, a in json.load(open(os.path.join(HERE, 'UI', 'UI_Animations.json'))).items():
        frames = [found['Pickup_%s_%02d' % (name, i)] for i in range(a['frames'])]
        flipbook('/Game/UI/Flipbooks', 'FB_Pickup_' + name, frames, a['fps'])
        books += 1
    unreal.log('Enemies, level, weapons and display: imported %d sprites and built %d flipbooks' % (sprites, books))

    kaveri_art.mark_imported('import_to_unreal.py')


main()
