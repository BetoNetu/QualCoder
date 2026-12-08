"""
A class to better organize some specific linux
behaviour checks thorught attributes and methods
"""
import os
import sys


class LinuxOnlyChecks:
    """
    A class to better organize some specific linux
    behaviour thorught attributes and methods
    """
    def __init__(self):
            """
            A class to better organize some specific linux
            behaviour thorught attributes and methods
            """
            self.linux:bool= sys.platform == 'linux'
            self.TILING_WAYLAND_DESKTOPS: list[str] = [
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
    def runs_wayland(self)-> bool:
        """
        A check for wayland
        """
        if self.linux is False:
            return False
        return os.environ.get('XDG_SESSION_TYPE',"None") == 'wayland'

    def tiling_wayland_compositor(self)-> bool:
        """
        A check if the user is running a pure Tiling Wayland Compositor
        """
        if self.linux is False or self.runs_wayland() is False:
            return False
        return os.environ.get('XDG_SESSION_DESKTOP',"None") in self.TILING_WAYLAND_DESKTOPS