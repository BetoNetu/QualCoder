# -*- coding: utf-8 -*-

"""
A file to better organize some specific linux
behaviour checks thorught attributes and methods

---
This file is part of QualCoder.

QualCoder is free software: you can redistribute it and/or modify it under the
terms of the GNU Lesser General Public License as published by the Free Software
Foundation, either version 3 of the License, or (at your option) any later version.

QualCoder is distributed in the hope that it will be useful, but WITHOUT ANY WARRANTY;
without even the implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.
See the GNU General Public License for more details.

You should have received a copy of the GNU Lesser General Public License along with QualCoder.
If not, see <https://www.gnu.org/licenses/>.

Author: Alberto Antonio Rebonatto Neto
https://github.com/ccbogel/QualCoder
https://qualcoder.wordpress.com/
https://qualcoder-org.github.io
https://qualcoder.org/
"""

import logging
import os
import re
import subprocess
from copy import deepcopy
from pathlib import Path
from sys import platform
from typing import Any

from PyQt6.QtWidgets import (
    QCheckBox,
    QVBoxLayout,
    QWidget,
)

from .GUI.ui_linux_only_settings_widget import Ui_LinuxSettings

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
    "hyprland",
    "river",
    "miracle-wm",
    "cagebreak",
    "velox",
    "mangowm",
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

LINUX_SETTING_DEFAULTS: dict[str, str] = {
    "linux_force_xcb": "False",
    "linux_force_glx": "False",
    "linux_disable_ffmpeg_hwdecoding": "False",
    "linux_disable_vlc": "False",
}

_GPU_LINE = re.compile(r"(?:VGA compatible controller|3D controller):\s+(?P<vendor>\S+)")

class LinuxDevice:
    """
    A class to better organize some specific linux
    behaviour thorught attributes and methods
    """

    def __init__(self):
        self.linux: bool = platform == 'linux'
        self.distro: str = self._distro()
        self.system_wayland: bool = self._runs_wayland()
        _res = self._tiling_wayland_compositor()
        self.compositor: str = _res[0]
        self.tiling_compositor: bool = _res[1]
        self.gpu_count: int = self._count_gpus()
        self.gpu_vendor: str = self._gpu_vendor_info()

    # decision predicates (pure, easy to test) 

    def am_i_GNOMEd(self)->bool:
        """Checks if the user is GNOMEd (aka, is running GNOME 
        - actually it checks for mutter because gnome-shell has
        two PIDs and mutter[GNOME's compositor don't])"""
        mutter_pid: bytes = (subprocess.run(
            ["pgrep","mutter"],
            check=False,
            capture_output=True
        )).stdout
        return mutter_pid != b''

    def needs_x11(self) -> bool:
        return (not self.system_wayland) or self.distro == "fedora"


    def reason_for_x11(self) -> str:
        if self.distro == "fedora":
            print("distro is Fedora (Qt Wayland is unreliable there)")
            return "distro is Fedora (Qt Wayland is unreliable there)"
        return "session is not Wayland"


    def needs_no_hw_decode(self) -> bool:
        return self.gpu_vendor == "NVIDIA" or self.gpu_count >= 2


    def reason_for_no_hw_decode(self) -> str:
        if self.gpu_vendor == "NVIDIA" and self.gpu_count >= 2:
            return "NVIDIA on a hybrid GPU setup"
        if self.gpu_vendor == "NVIDIA":
            return "NVIDIA GPU (FFmpeg probes CUDA even when unused)"
        return "hybrid GPU setup"


    def needs_no_vlc(self) -> bool:
        return (self.tiling_compositor
                or os.environ.get("QT_QPA_PLATFORM", "") == "wayland")

    # apply_* : write the env var (win over Qt's defaults) 

    def apply_no_hw_decode(self, reason: str) -> None:
        """Sets **QT_FFMPEG_DECODING_HW_DEVICE_TYPES** to **""**"""
        os.environ['QT_FFMPEG_DECODING_HW_DEVICE_TYPES'] = ""
        logging.getLogger("FORCEffmpegNoHW_ACCEL").warning(
            f"HW Accel backend forcefully-selected for Qt because {reason} "
        )


    def apply_glx(self, reason: str) -> None:
        """Sets **QT_XCB_GL_INTEGRATION** to **glx**"""
        os.environ['QT_XCB_GL_INTEGRATION'] = 'glx'
        logging.getLogger("FORCEglxForQT_XCB_GL_INTEGRATION").warning(
            f"glx backend forcefully-selected for Qt because {reason}"
        )


    def apply_xcb(self, reason: str) -> None:
        """Sets **QT_QPA_PLATFORM** to **xcb**"""
        os.environ['QT_QPA_PLATFORM'] = "xcb"
        logging.getLogger("ForceX11").warning(
            f"xcb backend forcefully-selected for Qt because of {reason}"
        )


    @staticmethod
    def is_qt_running_wayland() -> bool:
        """True when Qt loaded the 'wayland' plugin (not xcb/XWayland).
        **This method is meant to be called AFTER the programm (QApp)
        already started**."""
        if platform != "linux":
            return False
        from PyQt6.QtGui import QGuiApplication
        return QGuiApplication.platformName() == "wayland"

    # diagnostics

    def printer(self) -> None:
        """
        Prints some system info
        """
        if not self.linux:
            return
        print("Device Info:")
        print("============")
        for k, v in vars(self).items():
            print(f"{k}: {v}")
        print("============")
        print("Effective env:")
        print("============")
        for name in ("QT_QPA_PLATFORM", "QT_XCB_GL_INTEGRATION",
                     "QT_FFMPEG_DECODING_HW_DEVICE_TYPES", "QC_DISABLE_VLC"):
            print(f"  {name}={os.environ.get(name)!r}")

    def logger(self) -> None:
        """
        Logs some system info
        """
        if not self.linux:
            return
        logging.getLogger("SysInfo").info("Device Info:")
        logging.getLogger("SysInfo").info("============")
        for k, v in vars(self).items():
            logging.getLogger("SysInfo").info(f"{k}: {v}")
        logging.getLogger("SysInfo").info("============")
        logging.getLogger("SysInfo").info("Effective env:")
        logging.getLogger("SysInfo").info("============")
        for name in (
            "QT_QPA_PLATFORM", "QT_XCB_GL_INTEGRATION",
            "QT_FFMPEG_DECODING_HW_DEVICE_TYPES", "QC_DISABLE_VLC"
        ):
            logging.getLogger("SysInfo").info(
                f"{name}={os.environ.get(name,"None")!r}"
            )

    # detection helpers
    def _distro(self) -> str:
        """Machine distro ID from /etc/os-release's ID= (e.g. 'fedora', 'cachyos')"""
        if not self.linux:
            return "Not Linux"
        for path in (Path("/etc/os-release"), Path("/usr/lib/os-release")):
            if path.exists():
                result = subprocess.run(
                    f". {path} && echo $ID",
                    check=False, shell=True, capture_output=True, text=True
                )
                
                return result.stdout.strip()
        logging.getLogger("LinuxDevice").warning(
            "Unable to identify user distro"
        )
        return "Unknown"

    def _count_gpus(self) -> int:
        """Counts system's gpus"""
        if not self.linux:
            return 0
        try:
            result = subprocess.run(
                'lspci | grep -i -E "vga|3d|display" | wc -l',
                check=False, shell=True, capture_output=True, text=True
            )
            return int(result.stdout.strip())
        except FileNotFoundError:
            print("lspci not found. Please install pciutils.")
            return 0
        except subprocess.CalledProcessError as e:
            print(f"Error running lspci: {e}")
            return 0

    def _runs_wayland(self) -> bool:
        if not self.linux:
            return False
        return os.environ.get("XDG_SESSION_TYPE", "").strip() == "wayland"

    def _tiling_wayland_compositor(self) -> tuple[str, bool]:
        if not self.linux or not self.system_wayland:
            return "", False
        elif self.am_i_GNOMEd() is True:
            return "mutter", False
        
        raw = os.environ.get("XDG_SESSION_DESKTOP", "").strip().lower()
        # "niri-wayland" -> "niri", "hyprland" -> "hyprland"
        names = {raw, raw.split("-", 1)[0]}
        known = {c.lower() for c in TILING_WAYLAND_DESKTOPS}
        return raw, bool(names & known)

    def _gpu_vendor_info(self) -> str:
        if not self.linux:
            return ""
        try:
            out = subprocess.check_output(["lspci"], text=True)
        except (FileNotFoundError, subprocess.CalledProcessError) as e:
            print(f"lspci unavailable: {e}")
            return ""
        vendors = [
            m.group("vendor")
            for line in out.splitlines()
            if (m := _GPU_LINE.search(line))
        ]
        if any("nvidia" in v.lower() for v in vendors):
            return "NVIDIA"
        return vendors[0] if vendors else ""

def is_var_on_environ(var):
    """
    Cheks weather var is on os.environ
    """
    return var in os.environ

def xcb_active(settings_data: dict[str, Any]) -> bool:
    """Checks Wetaher xcb is active either via the env var or
    The setting"""
    value:bool=(os.environ.get("QT_QPA_PLATFORM","None") == "xcb"
            or settings_data.get("linux_force_xcb", "None") == "True")
    return value

def setup_linux_settings_inside_ini(
    settings_data: dict[str, Any],
    settings_updated: bool,
    device: LinuxDevice,
) -> tuple[dict[str, Any], bool]:
    """Resolve Linux env-var overrides.

    Priority for each setting:
      1. explicit env-var (non-empty) -> respect, do not persist
      2. persisted setting in INI     -> apply verbatim (user owns it)
      3. hardware auto-detection      -> persist + apply, ONLY on first
                                         run / when the key was just added
    """

    # Track which keys were just created this run so auto-detection only
    # runs once. On later runs the INI value is authoritative.
    newly_added: set[str] = set()
    for k, v in LINUX_SETTING_DEFAULTS.items():
        if k not in settings_data:
            settings_data[k] = v
            newly_added.add(k)
            settings_updated = True

    # X11 / xcb
    # Needs to be this way because in many cases the system already 
    # sets this variable to something. So if any of those three values
    # is passed (xcb, "" or "None") or the user has set it up manually
    # or is not set (Qt will decide).
    if is_var_on_environ("QT_QPA_PLATFORM") and \
    os.environ.get("QT_QPA_PLATFORM") != "wayland":
    # On some systems/distros this var QT_QPA_PLATFORM
    # Needs to be/is set to wayland by default so I need
    # to make it ignore it
        pass
    elif "linux_force_xcb" in newly_added and device.needs_x11():
        settings_data["linux_force_xcb"] = "True"
        device.apply_xcb(device.reason_for_x11())
        settings_updated = True
    elif settings_data["linux_force_xcb"] == "True":
        device.apply_xcb("persisted setting")

    # FFmpeg HW decoding
    # No QT_FFMPEG_DECODING_HW_DEVICE_TYPES, not QC's problemm
    # Qt or FFmpeg will choose
    if os.environ.get("QT_FFMPEG_DECODING_HW_DEVICE_TYPES","None") != "None":
        pass                                                  # user explicit
    elif "linux_disable_ffmpeg_hwdecoding" in newly_added and device.needs_no_hw_decode():
        settings_data["linux_disable_ffmpeg_hwdecoding"] = "True"
        device.apply_no_hw_decode(device.reason_for_no_hw_decode())
        settings_updated = True
    elif settings_data["linux_disable_ffmpeg_hwdecoding"] == "True":
        device.apply_no_hw_decode("persisted setting")

    # GLX (only meaningful on xcb + NVIDIA)
    if os.environ.get("QT_XCB_GL_INTEGRATION","None") != "None":
        pass                                                  # user explicit
    elif ("linux_force_glx" in newly_added
          #and xcb_active(settings_data) glx is harmless on wayland
          and device.gpu_vendor == "NVIDIA"):
        settings_data["linux_force_glx"] = "True"
        device.apply_glx("xcb + NVIDIA")
        settings_updated = True
    elif settings_data["linux_force_glx"] == "True":
        if xcb_active(settings_data):
            device.apply_glx("persisted setting")
        else:
            logging.getLogger("linux_force_glx").info(
                "linux_force_glx=True ignored: not using xcb"
            )

    # 4. VLC
    # QC_DISABLE_VLC is a boolean-ish env var. 
    # If it is set to the true values (1 or true in any case)
    env_no_vlc = os.environ.get("QC_DISABLE_VLC", "").lower() in ["1", "true"]
    if env_no_vlc is True:
        pass
    elif xcb_active(settings_data) is True:
        # Qt on Fedora is a mess, so its better to disable all Qt stuff on Wayland 
        if device.distro == 'fedora':
            print("fedora must have vlc")
    elif "linux_disable_vlc" in newly_added and device.needs_no_vlc():
        print("main check no vlc")
        settings_data["linux_disable_vlc"] = "True"
        settings_updated = True

    device.printer()
    device.logger()
    return settings_data, settings_updated

class LinuxOnlySettingWidget(QWidget):
    """
    Linux Only Settings Widget.
    Allow Users to check boxes for:

    - Enabling XWayland (xcb)
    - Enabling GLX (For NVIDIA GPUs on X11/XWayland)
    - Disable VLC (entirelly)
    - Disable FFmpeg Hardware decoding 
    """
    def __init__(self, settings: dict[str, Any], parent: QWidget | None = None):
        """
        Linux Only Settings Widget.
        Allow Users to check boxes for:

        - Enabling XWayland (xcb)
        - Enabling GLX (For NVIDIA GPUs on X11/XWayland)
        - Disable VLC (entirelly)
        - Disable FFmpeg Hardware decoding 
        """
        super().__init__(parent)
        self.settings: dict[str, Any] = settings
        self.ui = Ui_LinuxSettings()
        self.ui.setupUi(self)

        # ← THE FIX: Ui_LinuxSettings does not install a top-level layout,
        #   so self has sizeHint (-1,-1) and the grid row collapses to 0px.
        if self.layout() is None:
            lay = QVBoxLayout(self)
            lay.setContentsMargins(0, 0, 0, 0)
            for cb in (self.ui.xcb_checkbox,
                       self.ui.glx_checkbox,
                       self.ui.vlc_checkbox,
                       self.ui.ffmpeg_box):
                cb.setParent(self)
                lay.addWidget(cb)

        # Restore initial state from config
        self.set_initial_state_based_on_config(
            self.ui.xcb_checkbox, "linux_force_xcb", self.settings)
        self.set_initial_state_based_on_config(
            self.ui.glx_checkbox, "linux_force_glx", self.settings)
        self.set_initial_state_based_on_config(
            self.ui.vlc_checkbox, "linux_disable_vlc", self.settings)
        self.set_initial_state_based_on_config(
            self.ui.ffmpeg_box, "linux_disable_ffmpeg_hwdecoding", self.settings)

        # GLX and VLC depend on X11/XCB: lock them if XCB is off
        if not self.ui.xcb_checkbox.isChecked():
            self._toggle_enabled_status_x11_dependents(False)

        self.ui.xcb_checkbox.toggled.connect(self.xcb_box_state_changed)
        self.ui.glx_checkbox.toggled.connect(self.glx_box_state_changed)
        self.ui.vlc_checkbox.toggled.connect(self.vlc_box_state_changed)
        self.ui.ffmpeg_box.toggled.connect(self.ffmpeg_box_state_changed)

    @staticmethod
    def set_initial_state_based_on_config(
        checkbox: QCheckBox, key: str, settings: dict[str, Any]
    ) -> None:
        """
        Sets the defined state (checked or not) of the checkbox
        based on the setting it has.
        """
        if settings.get(key, "None") == "True":
            checkbox.setEnabled(True)
            checkbox.setChecked(True)

    def _set_checked_silently(self, checkbox: QCheckBox, value: bool) -> None:
        """Programmatic setChecked without re-firing the toggled handler."""
        checkbox.blockSignals(True)
        checkbox.setChecked(value)
        checkbox.blockSignals(False)

    def _toggle_enabled_status_x11_dependents(self, value:bool) -> None:
        """Visual only — no settings are modified."""
        self.ui.glx_checkbox.setEnabled(value)
        self.ui.vlc_checkbox.setEnabled(value)

    def xcb_box_state_changed(self, checked: bool) -> None:
        if not self._setting_is_not_None_str(self.settings, "linux_force_xcb"):
            self._set_checked_silently(self.ui.xcb_checkbox, False)
            self._toggle_enabled_status_x11_dependents(False)
            self.settings["linux_force_xcb"] = "False"
            return
        self.settings["linux_force_xcb"] = "True" if checked else "False"
        self._toggle_enabled_status_x11_dependents(checked)

    def glx_box_state_changed(self, checked: bool) -> None:
        if not self._setting_is_not_None_str(self.settings, "linux_force_glx"):
            self._set_checked_silently(self.ui.glx_checkbox, False)
            self.settings["linux_force_glx"] = "False"
            return
        self.settings["linux_force_glx"] = "True" if checked else "False"

    def vlc_box_state_changed(self, checked: bool) -> None:
        if not self._setting_is_not_None_str(self.settings, "linux_disable_vlc"):
            self._set_checked_silently(self.ui.vlc_checkbox, False)
            self.settings["linux_disable_vlc"] = "False"
            return
        self.settings["linux_disable_vlc"] = "True" if checked else "False"

    def ffmpeg_box_state_changed(self, checked: bool) -> None:
        if not self._setting_is_not_None_str(
            self.settings, "linux_disable_ffmpeg_hwdecoding"
        ):
            self._set_checked_silently(self.ui.ffmpeg_box, False)
            self.settings["linux_disable_ffmpeg_hwdecoding"] = "False"
            return
        self.settings["linux_disable_ffmpeg_hwdecoding"] = "True" if checked else "False"
        
    # Linux Only Settings Pannel
    @staticmethod
    def _setting_is_not_None_str(settings:dict[str,Any],key) -> bool:
        return str(settings.get(key,"None")) != 'None'

    @staticmethod
    def _setting_is_true(value: Any) -> bool:
        """Return True when a stored setting value represents an enabled state."""
        # copied and adapted from src/qualcoder/app.py
        return str(value).lower() == 'true'

                
