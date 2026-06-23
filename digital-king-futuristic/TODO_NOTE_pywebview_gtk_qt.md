# PyWebView native window - environment note

Current attempt failed because:
- GTK Python bindings missing (`gi` module not installed)
- QT bindings missing (`qtpy` missing)

To proceed with pywebview on this machine, install one GUI backend:
- GTK path (recommended on many Linux desktops): `sudo apt install -y python3-gi python3-gi-cairo gir1.2-gtk-3.0`
  then install/verify `gi` module in the venv/system.

- QT path: install Qt libraries + `qtpy` and a Qt binding (PyQt/PySide).

Until this is fixed, `launch_app.py` can’t open a native window.

