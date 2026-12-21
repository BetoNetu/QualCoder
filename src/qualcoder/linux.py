"""
A file to better organize some specific linux
behaviour checks thorught attributes and methods
"""
import os
from pathlib import Path


def linux_xdg_config_paths()->tuple[Path,Path,Path]:
    """
    A simple function that returns the XDG standart Linux path
    for fonts, logs, and configs.
    The XDG Standart:
    https://specifications.freedesktop.org/basedir/latest/#index
    ---

    ## Dirs

    qc_font_dir = ~/.local/state/qualcoder/
    qc_config_folder = ~/.config/qualCoder
    qc_state_folder = ~/.local/state/qualcoder

    ---

    ## Explanation

    On linux it is standart to have the so called dotfiles
    (configs, logs, fonts, etc) located on different places
    depending on the type of files:

    Usually:

    config files -> ~/.config/appname
    logs and other changing folders -> ~/.local/state/appname

    For app specific fonts this can varies, but it is usally
    put on ~/.local/share/appname/fonts/ or /usr/share/fonts
    but the latter may result in permission issues
    """
    home= Path('~').expanduser()
    
    dot_config=home/'.config'
    qc_config_folder=dot_config/"qualCoder"
    
    dot_local=home/'.local'
    
    dot_local_state=dot_local/'state'
    qc_state_folder=dot_local_state/"qualcoder"
    
    dot_local_share=dot_local/"share"
    qc_font_dir=dot_local_share/'qualcoder'/'fonts'

    xdg_config_home=os.environ.get("XDG_CONFIG_HOME","")
    if xdg_config_home is not None or xdg_config_home != "":
        qc_config_folder=Path(xdg_config_home)/'qualcoder'

    xdg_state_home=os.environ.get("XDG_STATE_HOME","")
    if xdg_state_home is not None or xdg_state_home != "":
        qc_state_folder=Path(xdg_state_home)/'qualcoder'
    
    xdg_data_home=os.environ.get("XDG_DATA_HOME","")
    if xdg_data_home is not None or xdg_data_home != "":
        qc_font_dir=Path(xdg_data_home)/'qualcoder'/'fonts'
    
    return qc_config_folder, qc_font_dir, qc_state_folder

linux_qc_config_folder, linux_qc_font_dir, linux_qc_state_folder=linux_xdg_config_paths()

def migrate_old_config_to_xdg(qc_config_folder:Path, qc_state_folder:Path, qc_font_dir:Path)->None:
    """Migrates from .qualcoder to the XDG compliant schema:
    
    **Dirs**

    qc_font_dir = ~/.local/state/qualcoder/
     - *.ttf

    qc_config_folder = ~/.config/qualCoder
     - config.ini

    qc_state_folder = ~/.local/state/qualcoder
     - QualCoder.log
     - 
    """
    if not (Path('~').expanduser()/".qualcoder").exists():
        return
    print("Older Linux QualCoder config schema found!")
    old_config_dir=Path('~').expanduser()/".qualcoder"
    # move
    for file in old_config_dir.iterdir():
        match file.suffix:
            case '.ini':
                print(f"Moving config.ini to {qc_config_folder}")
                file.rename(qc_config_folder/file.name)
            case '.log'|'.txt':
                print(f"Moving {file.name} to {qc_state_folder}")
                file.rename(qc_state_folder/file.name)
            case ".ttf":
                print(f"Moving {file.name} to {qc_font_dir}")
                file.rename(qc_font_dir/file.name)
        print("Moved!")
    if len(list(old_config_dir.iterdir())) < 1:
        print(f"Deleting {old_config_dir}")
        old_config_dir.rmdir()
        print(f" {old_config_dir} Deleted!")
    print("QualCoder config migration completed!")
    