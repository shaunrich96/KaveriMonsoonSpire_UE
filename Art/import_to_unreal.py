"""Imports the enemies, the bosses, the temple, the weather, Kaveri's weapons, the pickups and the on-screen display into Unreal and builds their flipbooks.

Runs by itself when the project opens and the art is new, see Content/Python/init_unreal.py.
By hand: Tools > Execute Python Script, then pick this file.
Kaveri has her own script, Art/Kaveri/import_to_unreal.py.
"""
import json
import os
import shutil
import tempfile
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


def import_sheet(sheet, root):
    """Imports one sheet, and returns its sprites by name."""
    path = os.path.join(HERE, sheet)
    picture = os.path.splitext(path)[0] + '.png'
    info = json.load(open(path))
    wanted = info['frames']
    if EAL.does_asset_exist(root + '/' + os.path.basename(picture)[:-4]):
        # Unreal's sheet importer refuses a sheet it has seen before, so the picture and its sprites are updated here
        import_file(picture, root + '/Textures')
    elif info['meta'].get('tight'):
        # Unreal's importer searches the whole picture five times for every sprite, minutes for a large boss. So it gets one, and update_sprites adds the others
        first = next(iter(wanted))
        with tempfile.TemporaryDirectory() as folder:
            shutil.copy(picture, folder)
            small = os.path.join(folder, os.path.basename(path))
            with open(small, 'w') as f:
                json.dump({'frames': {first: wanted[first]}, 'meta': info['meta']}, f)
            import_file(small, root)
    else:
        import_file(path, root)
    kaveri_art.update_sprites(info, root + '/Frames')

    found = {}
    for asset_path in EAL.list_assets(root, recursive=True, include_folder=False):
        if asset_path.rsplit('.', 1)[-1] not in wanted and asset_path.rsplit('.', 1)[-1] != os.path.basename(picture)[:-4]:
            continue    # the other places are in folders of the temple's
        asset = EAL.load_asset(asset_path)
        if isinstance(asset, unreal.Texture2D):     # no compression or mipmaps, like Kaveri. The largest bosses would take 250 MB each like that
            size = info['meta']['size']
            large = size['w'] * size['h'] > 4096 * 4096
            asset.set_editor_property('filter', unreal.TextureFilter.TF_BILINEAR)
            asset.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_BC7 if large else unreal.TextureCompressionSettings.TC_EDITOR_ICON)
            asset.set_editor_property('mip_gen_settings', unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
            EAL.save_loaded_asset(asset)
        elif isinstance(asset, unreal.PaperSprite) and asset.get_name() in wanted:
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
    for name in sorted(os.listdir(os.path.join(HERE, 'Level'))):
        region = name.split('_Sheet.')[0]
        if name.endswith('_Sheet.paper2dsprites') and region != 'Temple':
            sprites += len(import_sheet('Level/' + name, '/Game/Level/' + region))
    sprites += len(import_sheet('Weather/Weather_Sheet.paper2dsprites', '/Game/Weather'))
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
    sprites += len(import_sheet('UI/Title_Sheet.paper2dsprites', '/Game/UI/Title'))
    found = import_sheet('UI/Pickup_Sheet.paper2dsprites', '/Game/UI/Pickups')
    sprites += len(found)
    for name, a in json.load(open(os.path.join(HERE, 'UI', 'UI_Animations.json'))).items():
        frames = [found['Pickup_%s_%02d' % (name, i)] for i in range(a['frames'])]
        flipbook('/Game/UI/Flipbooks', 'FB_Pickup_' + name, frames, a['fps'])
        books += 1
    unreal.log('Enemies, level, weapons and display: imported %d sprites and built %d flipbooks' % (sprites, books))

    kaveri_art.mark_imported('import_to_unreal.py')


main()
