"""Imports Kaveri's sprites into Unreal and builds her flipbooks.

Runs by itself when the project opens and the art is new, see Content/Python/init_unreal.py.
By hand: Tools > Execute Python Script, then pick this file.
"""
import json
import os
import unreal
import kaveri_art

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = '/Game/Kaveri'
BOOKS = ROOT + '/Flipbooks'
EAL = unreal.EditorAssetLibrary


def import_file(name, folder):
    task = unreal.AssetImportTask()
    task.set_editor_property('filename', os.path.join(HERE, name))
    task.set_editor_property('destination_path', folder)
    task.set_editor_property('automated', True)
    task.set_editor_property('replace_existing', True)
    task.set_editor_property('save', True)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])


def import_sheet():
    sheet = 'Kaveri_Sheet.paper2dsprites'
    if EAL.does_asset_exist(ROOT + '/Textures/Kaveri_Sheet'):
        # Unreal's sheet importer refuses a sheet it has seen before, so the picture and its sprites are updated here
        import_file('Kaveri_Sheet.png', ROOT + '/Textures')
        kaveri_art.update_sprites(json.load(open(os.path.join(HERE, sheet))), ROOT + '/Frames')
    else:
        import_file(sheet, ROOT)


def assets_of(cls):
    found = {}
    for path in EAL.list_assets(ROOT, recursive=True, include_folder=False):
        asset = EAL.load_asset(path)
        if isinstance(asset, cls):
            found[asset.get_name()] = asset
    return found


def sharpen(texture):
    """No compression or mipmaps. Bilinear, because she is drawn a little larger than she shows on a 1080p screen."""
    texture.set_editor_property('filter', unreal.TextureFilter.TF_BILINEAR)
    texture.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_EDITOR_ICON)
    texture.set_editor_property('mip_gen_settings', unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
    EAL.save_loaded_asset(texture)


def flipbook(name, sprites, fps):
    path = BOOKS + '/' + name
    book = EAL.load_asset(path) if EAL.does_asset_exist(path) else None
    if book is None:
        book = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, BOOKS, unreal.PaperFlipbook, unreal.PaperFlipbookFactory())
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
    info = json.load(open(os.path.join(HERE, 'Kaveri_Animations.json')))
    anims, parts = info['animations'], info['jump_parts_first_last']
    import_sheet()

    sprites = assets_of(unreal.PaperSprite)
    wanted = ['Kaveri_%s_%02d' % (a, i) for a in anims for i in range(anims[a]['frames'])]
    missing = [n for n in wanted if n not in sprites]
    if missing:
        raise RuntimeError('%d of %d sprites were not imported, first: %s' % (len(missing), len(wanted), missing[0]))

    size = json.load(open(os.path.join(HERE, 'Kaveri_Sheet.paper2dsprites')))['meta'].get('pixels_per_unit', 1.0)
    for name in wanted:     # the character scales her too
        sprites[name].set_editor_property('pixels_per_unreal_unit', size)
        EAL.save_loaded_asset(sprites[name])
    for texture in assets_of(unreal.Texture2D).values():
        sharpen(texture)

    frames = lambda a, first, last: [sprites['Kaveri_%s_%02d' % (a, i)] for i in range(first, last + 1)]
    for a in (a for a in anims if a != 'Jump'):
        flipbook('FB_Kaveri_' + a, frames(a, 0, anims[a]['frames'] - 1), anims[a]['fps'])
    # The game lifts her off the moment jump is pressed, so rise begins at the push-off frame and skips the crouch
    parts['JumpRise'][0] = parts['JumpStart'][1]
    for part in ('JumpRise', 'JumpApex', 'JumpFall', 'JumpLand'):
        flipbook('FB_Kaveri_' + part, frames('Jump', *parts[part]), anims['Jump']['fps'])
    unreal.log('Kaveri: imported %d sprites and built %d flipbooks in %s' % (len(wanted), len(anims) + 3, BOOKS))

    kaveri_art.mark_imported('Kaveri/import_to_unreal.py')


main()
