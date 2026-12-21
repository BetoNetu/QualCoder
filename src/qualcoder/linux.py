"""
A file to better organize some specific linux
behaviour checks thorught attributes and methods
"""
from pathlib import Path


def linux_config_paths()->tuple[Path,Path,Path]:
    """
    A simple function that returns the XDG standart Linux path
    for fonts, logs, and configs
    
    ---

    ## Dirs

    font_dir = ~/.local/state/qualcoder/
    qc_config_folder = ~/.config/qualCoder
    qc_var_folder = ~/.var/qualcoder

    ---

    ## Explanation

    On linux it is standart to have the so called dotfiles
    (configs, logs, fonts, etc) located on different places
    depending on the type of files:

    Usually:

    config files -> ~/.config/appname
    logs and other changing folders -> ~/.var/appname

    For app specific fonts this can varies, but it is usally
    put on ~/.local/share/appname/fonts/ or /usr/share/fonts
    but the latter may result in permission issues
    """
    home= Path('~').expanduser()
    
    dot_config=home/'.config'
    
    dot_var=home/'.var'
    
    font_dir=home/'.local'/'state'/'qualcoder'/'fonts'
    

    qc_config_folder=dot_config/"qualCoder"
    qc_var_folder=dot_var/"qualcoder"

    return qc_config_folder, font_dir, qc_var_folder

linux_qc_config_folder, linux_font_dir, linux_qc_var_folder=linux_config_paths()

def migrate_old_config(qc_config_folder:Path, qc_var_folder:Path, font_dir:Path):
    """Migrates from .qualcoder to the XDG compliant schema"""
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
                print(f"Moving {file.name} to {qc_var_folder}")
                file.rename(qc_var_folder/file.name)
            case ".ttf":
                print(f"Moving {file.name} to {font_dir}")
                file.rename(font_dir/file.name)
        print("Moved!")
    if len(list(old_config_dir.iterdir())) < 1:
        print(f"Deleting {old_config_dir}")
        old_config_dir.rmdir()
        print(f" {old_config_dir} Deleted!")
    print("QualCoder config migration completed!")
    