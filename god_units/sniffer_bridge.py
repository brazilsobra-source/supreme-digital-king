import ctypes

_lib = ctypes.CDLL("/usr/local/lib/libsniffer.so")
_lib.start_sniff.argtypes = [ctypes.c_char_p]


def start(interface="eth0") -> None:
    _lib.start_sniff(interface.encode())
