"""Wait out Dropbox, OneDrive or antivirus holding a file open (Windows)."""
import os
import time


def patiently(operation, *args, timeout=30):
    """Call operation(*args), retrying while Windows says a file is in use."""
    deadline = time.monotonic() + timeout
    delay = 0.01
    while True:
        try:
            return operation(*args)
        except PermissionError:
            if os.name != "nt" or time.monotonic() > deadline:
                raise
            time.sleep(delay)
            delay = min(delay * 2, 0.25)


def remove_tree(path, timeout=30):
    """shutil.rmtree that waits for locks and doesn't mind a missing folder."""
    import shutil

    def attempt():
        try:
            shutil.rmtree(path)
        except FileNotFoundError:
            pass

    patiently(attempt, timeout=timeout)
