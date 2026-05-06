import math
import sys
import ctypes
from .clib_lookup import CLIBLookup

class timespec(ctypes.Structure):
    _fields_ = [("sec", ctypes.c_long), ("nsec", ctypes.c_long)]
    __slots__ = [name for name,type in _fields_]

    @classmethod
    def from_seconds(cls, secs):
        c = cls()
        c.seconds = secs
        return c
    
    @property
    def seconds(self):
        return self.sec + self.nsec / 1000000000

    @seconds.setter
    def seconds(self, secs):
        x, y = math.modf(secs)
        self.sec = int(y)
        self.nsec = int(x * 1000000000)


class itimerspec(ctypes.Structure):
    _fields_ = [("interval", timespec),("value", timespec)]
    __slots__ = [name for name,type in _fields_]
    
    @classmethod
    def from_seconds(cls, interval, value):
        spec = cls()
        spec.interval.seconds = interval
        spec.value.seconds = value
        return spec


# Linux-only timerfd_* syscalls. On non-Linux platforms (macOS), libc has no
# such symbols, so binding them at module load time crashes the import. Provide
# stubs that raise NotImplementedError ONLY when actually called, so the module
# loads cleanly and code paths that don't use RecurrentThread (e.g. the bridge,
# xr_teleoperate's hand controller which uses threading.Thread directly, and
# inspire_sdkpy.inspire_sdk's ModbusDataHandler which only uses Thread) keep
# working on macOS.
if sys.platform.startswith("linux"):
    # function timerfd_create
    timerfd_create = CLIBLookup("timerfd_create", ctypes.c_int, (ctypes.c_long, ctypes.c_int))

    # function timerfd_settime
    timerfd_settime = CLIBLookup("timerfd_settime", ctypes.c_int, (ctypes.c_int, ctypes.c_int, ctypes.POINTER(itimerspec), ctypes.POINTER(itimerspec)))

    # function timerfd_gettime
    timerfd_gettime = CLIBLookup("timerfd_gettime", ctypes.c_int, (ctypes.c_int, ctypes.POINTER(itimerspec)))
else:
    def _timerfd_unsupported(*args, **kwargs):
        raise NotImplementedError(
            f"timerfd_* syscalls are Linux-only; sys.platform={sys.platform!r}. "
            "RecurrentThread cannot be used on this platform — use threading.Thread "
            "with time.sleep loops instead."
        )
    timerfd_create = _timerfd_unsupported
    timerfd_settime = _timerfd_unsupported
    timerfd_gettime = _timerfd_unsupported
