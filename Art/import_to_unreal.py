"""Imports the enemies, the bosses, the temple and Kaveri's weapons into Unreal and builds their flipbooks.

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


def import_sheet(sheet, root):
    """Imports one sheet, and returns its sprites by name."""
    path = os.path.join(HERE, sheet)
    picture = os.path.splitext(path)[0] + '.png'
    had_picture = EAL.does_asset_exist(root + '/Textures/' + os.path.basename(picture)[:-4])
    import_file(path, root)
    if had_picture:     # the sheet importer keeps the old picture
        import_file(picture, root + '/Textures')

    wanted = json.load(open(path))['frames']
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
    sprites = len(import_sheet('Level/Temple_Sheet.paper2dsprites', '/Game/Level'))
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
    unreal.log('Enemies, level and weapons: imported %d sprites and built %d flipbooks' % (sprites, books))

    kaveri_art.mark_imported('import_to_unreal.py')


main()
