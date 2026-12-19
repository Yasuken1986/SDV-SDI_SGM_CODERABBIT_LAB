"""Scoped private publication anchored to an already opened directory."""
from contextlib import contextmanager
import os
from pathlib import Path
import secrets
import shutil
import stat

from experimentos.consenso_1.adaptador_termux import Rejected, publish


def verify_parent(path, fd):
    current = os.stat(path, follow_symlinks=False)
    held = os.fstat(fd)
    if (not stat.S_ISDIR(current.st_mode) or not os.path.samestat(current, held)
            or held.st_uid != os.getuid() or held.st_mode & 0o077):
        raise ValueError("private_destination_parent_changed")


@contextmanager
def staging(parent_fd):
    # SoundFile and the existing verified writers take paths. The procfs path
    # refers to the held directory, not to its original pathname.
    if not shutil.rmtree.avoids_symlink_attacks:
        raise OSError("descriptor_relative_cleanup_unavailable")
    token = ".c456-" + secrets.token_hex(16)
    os.mkdir(token, mode=0o700, dir_fd=parent_fd)
    identity = os.stat(token, dir_fd=parent_fd, follow_symlinks=False)
    fd = None
    try:
        fd = os.open(token, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent_fd)
        if not os.path.samestat(identity, os.fstat(fd)):
            raise ValueError("staging_identity_changed")
        path = Path(f"/proc/self/fd/{fd}")
        if not os.path.samestat(path.stat(), os.fstat(fd)):
            raise OSError("descriptor_path_unavailable")
        yield token, path
    finally:
        try:
            entry = os.stat(token, dir_fd=parent_fd, follow_symlinks=False)
        except FileNotFoundError:  # Successfully promoted.
            pass
        else:
            if os.path.samestat(entry, identity):
                shutil.rmtree(token, dir_fd=parent_fd)
        finally:
            if fd is not None:
                os.close(fd)


def promote(parent_fd, token, path, target, publisher=publish):
    verify_parent(target.parent, parent_fd)
    if not os.path.samestat(path.stat(), os.stat(token, dir_fd=parent_fd, follow_symlinks=False)):
        raise ValueError("staging_identity_changed")
    publisher(parent_fd, token, parent_fd, target.name)


def failure_report(target, parent_fd, payload):
    """Publish an already serialized diagnostic, without a DSP staging directory."""
    verify_parent(target.parent, parent_fd)
    name = ".c456-report-" + secrets.token_hex(16)
    fd = os.open(name, os.O_RDWR | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600,
                 dir_fd=parent_fd)
    with os.fdopen(fd, "w+b") as stream:
        identity = os.fstat(stream.fileno())
        try:
            stream.write(payload)
            stream.flush()
            stream.seek(0)
            if stream.read() != payload:
                raise OSError("report_readback_mismatch")
            verify_parent(target.parent, parent_fd)
            if not os.path.samestat(identity, os.stat(name, dir_fd=parent_fd, follow_symlinks=False)):
                raise ValueError("diagnostic_identity_changed")
            publish(parent_fd, name, parent_fd, target.name + ".failure.json")
        finally:
            try:
                entry = os.stat(name, dir_fd=parent_fd, follow_symlinks=False)
            except FileNotFoundError:
                pass
            else:
                if os.path.samestat(entry, identity):
                    os.unlink(name, dir_fd=parent_fd)
