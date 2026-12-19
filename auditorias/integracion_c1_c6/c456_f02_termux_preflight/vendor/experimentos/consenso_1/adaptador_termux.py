import ctypes
import os


class Rejected(ValueError):
    """El expediente o el resultado no se puede publicar."""


def publish(source_fd, source, target_fd, target):
    try:
        # The process namespace exposes libc in Termux and glibc on Linux.
        rename = ctypes.CDLL(None, use_errno=True).renameat2
    except AttributeError as exc:
        raise Rejected("libc no expone renameat2; publicación cancelada") from exc
    rename.argtypes = (ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p,
                       ctypes.c_uint)
    rename.restype = ctypes.c_int
    if rename(source_fd, os.fsencode(source), target_fd, os.fsencode(target), 1) != 0:
        error = ctypes.get_errno()
        raise OSError(error, os.strerror(error), target)
