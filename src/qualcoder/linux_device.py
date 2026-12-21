"""
A class to better organize some specific linux
behaviour checks thorught attributes and methods
"""
import logging
import os
import re
import subprocess
import sys
from pathlib import Path

## 1. Select the X11 (XWayland) platform backend
#os.environ["QT_QPA_PLATFORM"] = "xcb"
#
## 2. Within that xcb backend, force the use of EGL for OpenGL
#os.environ["QT_XCB_GL_INTEGRATION"] = "glx"
#
## 3. (Recommended) Keep software decoding to avoid the FFmpeg CUDA probe
#os.environ["QT_FFMPEG_DECODING_HW_DEVICE_TYPES"] = ""
TILING_WAYLAND_DESKTOPS: list[str] = [
    "sway",
    "Hyprland",
    "river",
    "miracle-wm",
    "cagebreak",
    "velox",
    "Velox",
    "VELOX",
    "Mangowm",
    "niri",
    "wlroots",
    "dwl",
    "qtile",
]
"""
A list for the Tiling Wayland compositors for Linux and 
theirs' $XDG_SESSION_DESKTOP values added on helpers to be imported
if needed in more than 1 file
"""

def linux_config_paths()->tuple[Path,Path,Path]:
    """A simple function that returns the standart Linux path
    for fonts, logs, and configs"""
    home= Path('~').expanduser()
    dot_config=home/'.config'
    dot_var=home/'.var'
    font_dir=home/'.local'/'share'/'qualcoder'/'fonts'
    qc_config_folder=dot_config/"qualCoder"
    qc_var_folder=dot_var/"qualcoder"

    return qc_config_folder, font_dir, qc_var_folder

class LinuxDevice:
    """
    A class to better organize some specific linux
    behaviour thorught attributes and methods
    """
    def __init__(self):
            """
            A class to better organize some specific linux
            behaviour thorught attributes and methods
            """
            # We Just instatietated the class and got the default values
            self.linux:bool = sys.platform == 'linux'
            self.distro:str|None=self._distro()
            self.system_wayland:bool|None = self._runs_wayland()
            self.compositor,self.tiling_compositor=self._tiling_wayland_compositor()
            self.gpu_count: int | None=self._count_gpus()
            self.gpu_vendor: str | None=self._gpu_vendor_info()
            self.QT_QPA_PLATFORM: str | None=self._get_QT_QPA_PLATFORM()
            self.QT_XCB_GL_INTEGRATION: str | None=self._get_QT_XCB_GL_INTEGRATION()
            self.QT_FFMPEG_DECODING_HW_DEVICE_TYPES: str | None=self._get_QT_FFMPEG_DECODING_HW_DEVICE_TYPES()
            self._logger()

    def force_disable_ffmpeg_HWdecoding(self, reason):
        """Sets **QT_FFMPEG_DECODING_HW_DEVICE_TYPES** to **""** """
        os.environ.setdefault('QT_FFMPEG_DECODING_HW_DEVICE_TYPES', "")
        logging.getLogger("FORCEffmpegNoHW_ACCEL").warning(f"HW Accel backend forcefully-selected for Qt because {reason} ")

    def force_glx(self,reason:str)->None:
        """Sets **QT_XCB_GL_INTEGRATION** to **glx**"""
        os.environ.setdefault('QT_XCB_GL_INTEGRATION', 'glx')
        logging.getLogger("FORCEglxForQT_XCB_GL_INTEGRATION").warning(f"glx backend forcefully-selected for Qt because {reason}")

    def force_x11(self,reason:str)->None:
        """Sets **QT_QPA_PLATFORM** to **xcb**"""
        os.environ.setdefault('QT_QPA_PLATFORM', 'xcb')
        logging.getLogger("ForceX11").warning(f"xcb backend forcefully-selected for Qt because of {reason}")

    @staticmethod
    def is_native_wayland() -> bool:
        """True when Qt loaded the 'wayland' plugin (not xcb/XWayland).
        **This method is meant to be called AFTER the programm (QApp)
        already started**."""
        if sys.platform != "linux":
            return False
        from PyQt6.QtGui import QGuiApplication
        return QGuiApplication.platformName() == "wayland"

    def _logger(self)->None:
        """
        A simple logger for the startup values of the user's system.
        These values are just are not sent anywhere outside users PC
        and meerely serve to better diagnose eventual linux issue's
        """
        device=self
        if device.linux is False:
            return
        logging.getLogger("LinuxDevice").debug("Device Info:")
        logging.getLogger("LinuxDevice").debug("============")
        logging.getLogger("LinuxDevice").debug("Startup values:")
        logging.getLogger("LinuxDevice").debug("============")
        for var in vars(device):
            string=f"{var}: {getattr(device,f"{var}")}"
            logging.getLogger("Device").debug(string)

    def _distro(self)->str|None:
        """Get distro name"""
        if self.linux is False:
            return None 
        os_release_etc=Path("/etc/os-release")
        os_release_usr=Path("/usr/lib/os-release")
        if os_release_etc.exists():
            os_release_path=os_release_etc
        else:
            if os_release_usr.exists():
                os_release_path=os_release_usr
            else:
                logging.getLogger("LinuxDevice").warning("Unable to identify user distro")
                return "Unknown"
        
        result=subprocess.run(
            f". {os_release_path} && echo $PRETTY_NAME", check=False, shell=True, capture_output= True, text=True
        )
        return result.stdout.strip()

    def _count_gpus(self)->int|None:
        """Counts system's gpus"""
        if self.linux is False:
            return None 
        try:
            result = subprocess.run(
                'lspci | grep -i -E "vga|3d|display" | wc -l',
                check=False, shell=True, capture_output=True, text=True
            )
            return int(result.stdout.strip())
        except FileNotFoundError:
            print("lspci not found. Please install pciutils.")
            return None
        except subprocess.CalledProcessError as e:
            print(f"Error running lspci: {e}")
            return None

    def _get_QT_QPA_PLATFORM(self)->str|None:
        """Get $QT_QPA_PLATFORM value. This variable
        is reponsible for setting xcb(X11) or wayland.
        Graphical backend. On linux QT defaults to Wayland
        This variable is usually passed by the user"""
        if self.linux is False:
            return None 
        value=os.environ.get("QT_QPA_PLATFORM","None")
        return value if value != "None" else None
    
    def _get_QT_XCB_GL_INTEGRATION(self)->str|None:
        """Get $QT_XCB_GL_INTEGRATION. This variable
        is reponsible for setting up the xcb integration
        with OpenGL.This variable is usually passed by the user.
        With Nvidia """
        if self.linux is False:
            return None
        value=os.environ.get("QT_XCB_GL_INTEGRATION","None")
        return value if value != "None" else None

    def _get_QT_FFMPEG_DECODING_HW_DEVICE_TYPES(self)->str|None:
        """Get $QT_FFMPEG_DECODING_HW_DEVICE_TYPES. This variable
        is reponsible for setting up ffmpeg's Hardware Decoding backend
        (OpenGL, Vulkan or CUDA).
        Deafult is "".
        **It is recomended to keep it Disabled**
        This variable is usually passed by the user."""
        if self.linux is False:
            return None
        value=os.environ.get("QT_FFMPEG_DECODING_HW_DEVICE_TYPES","None")
        return value if value != "None" else None
    
    def _runs_wayland(self)-> bool:
        """
        A check for wayland
        """
        if self.linux is False:
            return False
        # FOO is a check to test the printing of the variables
        return os.environ.get("XDG_SESSION_TYPE","None") == "wayland" 

    def _tiling_wayland_compositor(self)-> tuple[str|None,bool|None]:
        """
        A check if the user is running a pure Tiling Wayland Compositor
        """
        if self.linux is False or self.system_wayland is False:
            return None, None
        compositor=os.environ.get('XDG_SESSION_DESKTOP',"None")
        if compositor in TILING_WAYLAND_DESKTOPS:
            return compositor, True  
        return compositor, False
    
    def _gpu_vendor_info(self)->str|None:
        """
        Updates the gpu_vendor
        """
        if self.linux is False:
            return None

        gpus_vendors = []
        try:
            result = subprocess.run(["lspci"],capture_output=True,text=True,check=True)
            pattern = re.compile(r'[VGA compatible controller|3D controller]: (.*?) (.*?)(?: \[.*\])?$')
            i=0
            for line in result.stdout.splitlines():
                if "VGA compatible controller" in line or "3D controller" in line:
                    line=line.replace("Corporation","")
                    match = pattern.search(line)
                    if match:
                        i += 1
                        vendor, _ = match.groups()
                        
                        gpus_vendors.append(vendor.strip())
                        
        except FileNotFoundError:
            print("lspci not found. Please install pciutils.")
            return None
        except subprocess.CalledProcessError as e:
            print(f"Error running lspci: {e}")
            return None
        # Maybe a different approach is needed
        if "NVIDIA" in gpus_vendors:
            return "NVIDIA"
        if  "NVIDIA" not in gpus_vendors:
            return gpus_vendors[0] 
            # returns the first GPU vendor name

device=LinuxDevice()
"""
An LinuxDevice instance that it is used to better organize and define
specific linux behaviour thorught attributes and methods.

Whenever `sys.platform != 'linux'` all the other methods and attrs are
either False or None
"""
linux_paths=linux_config_paths()
"""

## Dirs

font_dir = ~/.local/share/qualcoder/fonts
qc_config_folder = ~/.config/qualCoder
qc_var_folder = ~/.var/"qualcoder"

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
# Example usage for logging
if __name__ == "__main__":
    device=LinuxDevice()
    print("Device Info:")
    print("============")
    for var in vars(device):
        string=f"{var}: {getattr(device,f"{var}")}"
        print(string)