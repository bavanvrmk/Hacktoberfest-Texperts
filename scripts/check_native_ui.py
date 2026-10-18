"""Smoke-check native presentation without dispatching any automation command."""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
from PyQt5.QtWidgets import QApplication
from ui.spotlight import SpotlightUI
from ui.theme import THEMES
from ui.toast import ToastWidget

qt = QApplication([])
palette = SpotlightUI()
try:
    for key in THEMES:
        palette.apply_theme(key)
        palette.update_idletasks()
        assert palette.current_theme == THEMES[key]
        assert len(palette._row_widgets) > 0
        palette._on_key_down(None)
        assert palette.selected_index == 1
    palette.search_var.set('unique custom command for UI check')
    palette._update_suggestions()
    assert palette._row_widgets[0]['item']['id'] == 'custom_run'
    palette.search_var.set('')
    palette._set_category('VISION')
    assert all(row['item']['category'] == 'VISION' for row in palette._row_widgets)
    toast = ToastWidget('UI verification', 'No automation was executed.', duration=1)
    qt.processEvents()
    assert toast.accessibleName() == 'UI verification'
    toast.close()
    print('Native palette: three themes, keyboard selection, filtering, custom input, and toast construction passed.')
finally:
    palette.destroy()
