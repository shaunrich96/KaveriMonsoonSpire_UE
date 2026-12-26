"""Imports the sound effects and the music. Unreal runs this by itself when the project opens, see Content/Python/init_unreal.py.

To run it by hand: Tools > Execute Python Script. Running it again replaces the sounds and removes those that are gone.
"""
import os
import unreal
import kaveri_art

HERE = os.path.dirname(os.path.abspath(__file__))
EAL = unreal.EditorAssetLibrary
SCRIPT = 'Sound/import_to_unreal.py'


def import_folder(folder):
    target = '/Game/Sound/' + folder
    names = sorted(n for n in os.listdir(os.path.join(HERE, folder)) if n.endswith(('.wav', '.ogg')))
    tasks = []
    for name in names:
        task = unreal.AssetImportTask()
        task.filename = os.path.join(HERE, folder, name)
        task.destination_path = target
        task.automated = task.replace_existing = True
        task.save = False
        tasks.append(task)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)

    wanted = {os.path.splitext(n)[0] for n in names}
    for path in EAL.list_assets(target, recursive=False):
        if path.split('.')[-1] not in wanted:
            EAL.delete_asset(path)

    count = 0
    for name in sorted(wanted):
        sound = EAL.load_asset(target + '/' + name)
        if sound is None:
            unreal.log_error('Kaveri: %s/%s was not imported' % (folder, name))
            continue
        if folder == 'Music':
            sound.set_editor_property('looping', name != 'LevelClear')
            # A part that is faded out goes on without a sound, so that calm and fight stay in step
            sound.set_editor_property('virtualization_mode', unreal.VirtualizationMode.PLAY_WHEN_SILENT)
            # The first second is there at once, so that both start in the same moment
            sound.set_editor_property('loading_behavior', unreal.SoundWaveLoadingBehavior.FORCE_INLINE)
        EAL.save_loaded_asset(sound, only_if_is_dirty=False)
        count += 1
    return count, len(wanted)


def main():
    effects, music = import_folder('Effects'), import_folder('Music')
    unreal.log('Sound: imported %d effects and %d pieces of music' % (effects[0], music[0]))
    if effects[0] == effects[1] and music[0] == music[1]:
        kaveri_art.mark_imported(SCRIPT)


main()
