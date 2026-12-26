"""Unreal runs this by itself when the project opens. It imports the art if this computer doesn't have it yet."""
import os
import runpy
import traceback
import unreal
import kaveri_art

_tick = None


def _import_missing_art(_delta):
    # The importer needs the editor window, and the list of what is already imported
    if unreal.AssetRegistryHelpers.get_asset_registry().is_loading_assets():
        return
    unreal.unregister_slate_post_tick_callback(_tick)

    try:
        scripts = [s for s in kaveri_art.IMPORTS if kaveri_art.needs_import(s)]
        if not scripts:
            return
        with unreal.ScopedSlowTask(len(scripts), 'Importing the art of the game. This is needed once and takes several minutes.') as task:
            task.make_dialog(False)
            for script in scripts:
                unreal.log('Kaveri: importing the art with Art/' + script)
                task.enter_progress_frame(1)
                runpy.run_path(os.path.join(kaveri_art.ART, script))
        unreal.log('Kaveri: the art is ready')
    except Exception:
        unreal.log_error('Kaveri: the art was not imported.\n' + traceback.format_exc())
        unreal.EditorDialog.show_message(
            'Kaveri: Monsoon Spire',
            "The game's pictures and sounds could not be imported, so characters may be missing or show as plain shapes, and the game may be silent.\n\n"
            'Window > Output Log says why. Opening the project again tries once more.',
            unreal.AppMsgType.OK)


# The online build runs the import scripts itself
if unreal.is_editor() and not unreal.SystemLibrary.is_unattended():
    _tick = unreal.register_slate_post_tick_callback(_import_missing_art)
