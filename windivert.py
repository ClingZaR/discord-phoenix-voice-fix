"""Minimal ctypes wrapper for WinDivert 2.2 (network layer).

Requires WinDivert.dll and WinDivert64.sys in the same folder (official
signed release from github.com/basil00/WinDivert). Must run elevated.
"""
import ctypes, os, sys
from ctypes import wintypes


def basedir():
    """Folder to load WinDivert.dll / .sys and data files from.
    Next to the .exe when frozen by PyInstaller, else next to this script."""
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


_here = basedir()
os.add_dll_directory(_here)
_dll = ctypes.WinDLL(os.path.join(_here, "WinDivert.dll"))

LAYER_NETWORK = 0
FLAG_SNIFF = 0x0001
FLAG_DROP = 0x0002
FLAG_RECV_ONLY = 0x0004
FLAG_SEND_ONLY = 0x0008
INVALID_HANDLE_VALUE = ctypes.c_void_p(-1).value


class _DataNetwork(ctypes.Structure):
    _fields_ = [("IfIdx", ctypes.c_uint32), ("SubIfIdx", ctypes.c_uint32)]


class WinDivertAddress(ctypes.Structure):
    # WINDIVERT_ADDRESS, 2.2 layout (80 bytes)
    _fields_ = [
        ("Timestamp", ctypes.c_int64),
        ("Layer", ctypes.c_uint32, 8),
        ("Event", ctypes.c_uint32, 8),
        ("Sniffed", ctypes.c_uint32, 1),
        ("Outbound", ctypes.c_uint32, 1),
        ("Loopback", ctypes.c_uint32, 1),
        ("Impostor", ctypes.c_uint32, 1),
        ("IPv6", ctypes.c_uint32, 1),
        ("IPChecksum", ctypes.c_uint32, 1),
        ("TCPChecksum", ctypes.c_uint32, 1),
        ("UDPChecksum", ctypes.c_uint32, 1),
        ("Reserved1", ctypes.c_uint32, 8),
        ("Reserved2", ctypes.c_uint32),
        ("Network", _DataNetwork),
        ("_pad", ctypes.c_uint8 * 56),
    ]


_dll.WinDivertOpen.restype = ctypes.c_void_p
_dll.WinDivertOpen.argtypes = [ctypes.c_char_p, ctypes.c_int,
                               ctypes.c_int16, ctypes.c_uint64]
_dll.WinDivertRecv.restype = wintypes.BOOL
_dll.WinDivertRecv.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_uint,
                               ctypes.POINTER(ctypes.c_uint),
                               ctypes.POINTER(WinDivertAddress)]
_dll.WinDivertSend.restype = wintypes.BOOL
_dll.WinDivertSend.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_uint,
                               ctypes.POINTER(ctypes.c_uint),
                               ctypes.POINTER(WinDivertAddress)]
_dll.WinDivertClose.argtypes = [ctypes.c_void_p]
_dll.WinDivertHelperCalcChecksums.restype = wintypes.BOOL
_dll.WinDivertHelperCalcChecksums.argtypes = [ctypes.c_void_p, ctypes.c_uint,
                                              ctypes.POINTER(WinDivertAddress),
                                              ctypes.c_uint64]


class WinDivert:
    def __init__(self, filt, flags=0, priority=0):
        self.h = _dll.WinDivertOpen(filt.encode(), LAYER_NETWORK, priority, flags)
        if self.h == INVALID_HANDLE_VALUE or self.h is None:
            raise ctypes.WinError(ctypes.get_last_error())

    def recv(self, bufsize=65535):
        buf = ctypes.create_string_buffer(bufsize)
        addr = WinDivertAddress()
        rlen = ctypes.c_uint(0)
        if not _dll.WinDivertRecv(self.h, buf, bufsize, ctypes.byref(rlen),
                                  ctypes.byref(addr)):
            raise ctypes.WinError(ctypes.get_last_error())
        return buf.raw[:rlen.value], addr

    def send(self, data, addr):
        buf = ctypes.create_string_buffer(data, len(data))
        slen = ctypes.c_uint(0)
        if not _dll.WinDivertSend(self.h, buf, len(data), ctypes.byref(slen),
                                  ctypes.byref(addr)):
            raise ctypes.WinError(ctypes.get_last_error())
        return slen.value

    def calc_checksums(self, data, addr):
        buf = ctypes.create_string_buffer(data, len(data))
        _dll.WinDivertHelperCalcChecksums(buf, len(data), ctypes.byref(addr), 0)
        return buf.raw[:len(data)]

    def close(self):
        if self.h:
            _dll.WinDivertClose(self.h)
            self.h = None
