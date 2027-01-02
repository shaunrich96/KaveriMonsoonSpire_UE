"""Imports the pictures and sounds that this computer doesn't have yet. make_setup.ps1 runs it in Unreal without anyone there."""
import os
import runpy
import traceback
import unreal
import kaveri_art

DONE = os.path.join(kaveri_art.PROJECT, 'Saved', 'MakeSetup', 'art_ready')

for script in [s for s in kaveri_art.IMPORTS if kaveri_art.needs_import(s)]:
    unreal.log('Kaveri: importing the art with Art/' + script)
    try:
        runpy.run_path(os.path.join(kaveri_art.ART, script), run_name='__main__')
    except Exception:
        unreal.log_error('Kaveri: the art was not imported.\n' + traceback.format_exc())

if not any(kaveri_art.needs_import(s) for s in kaveri_art.IMPORTS):
    os.makedirs(os.path.dirname(DONE), exist_ok=True)
    open(DONE, 'w').close()
    unreal.log('Kaveri: the art is ready')
