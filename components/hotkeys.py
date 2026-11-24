"""Ownership of the global F4 shortcut when multiple bot windows are open."""

import weakref


_windows = []


def register(window):
    _windows.append(weakref.ref(window))


def unregister(window):
    _windows[:] = [ref for ref in _windows if ref() is not None and ref() is not window]


def is_owner(window):
    _windows[:] = [ref for ref in _windows if ref() is not None]
    return bool(_windows) and _windows[-1]() is window
