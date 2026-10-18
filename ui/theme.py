"""Presentation tokens shared by the native command palette and notifications."""
import sys

THEMES = {
    'neo_brutalist': {
        'name': 'Studio Light', 'bg_canvas': '#F6F7F9', 'bg_card': '#FFFFFF',
        'bg_entry': '#F6F7F9', 'bg_row': '#FFFFFF', 'bg_row_hover': '#F0F2F5',
        'bg_row_active': '#FFF4DA', 'border_color': '#DFE3E9', 'accent': '#F1BE56',
        'accent_text': '#30240D', 'coral': '#B93838', 'mint': '#247653',
        'sky': '#2764A2', 'lavender': '#7956A2', 'text_main': '#202632',
        'text_muted': '#626B79', 'text_dim': '#626B79',
    },
    'retro_ivory': {
        'name': 'Warm Ivory', 'bg_canvas': '#F4F1EA', 'bg_card': '#FFFDF8',
        'bg_entry': '#F4F1EA', 'bg_row': '#FFFDF8', 'bg_row_hover': '#EEE9DF',
        'bg_row_active': '#F4E7C9', 'border_color': '#DED8CB', 'accent': '#F1BE56',
        'accent_text': '#30240D', 'coral': '#B93838', 'mint': '#247653',
        'sky': '#2764A2', 'lavender': '#7956A2', 'text_main': '#302E29',
        'text_muted': '#716B60', 'text_dim': '#716B60',
    },
    'dark_brutalist': {
        'name': 'Slate Dark', 'bg_canvas': '#15191F', 'bg_card': '#1D232C',
        'bg_entry': '#181E26', 'bg_row': '#1D232C', 'bg_row_hover': '#28313D',
        'bg_row_active': '#393121', 'border_color': '#35404E', 'accent': '#F1BE56',
        'accent_text': '#30240D', 'coral': '#B93838', 'mint': '#247653',
        'sky': '#2764A2', 'lavender': '#7956A2', 'text_main': '#EDF0F5',
        'text_muted': '#A9B4C3', 'text_dim': '#A9B4C3',
    },
}


def motion_enabled():
    """Honor the Windows client-area animation accessibility preference."""
    if sys.platform == 'win32':
        try:
            import ctypes
            enabled = ctypes.c_int(1)
            if ctypes.windll.user32.SystemParametersInfoW(0x1042, 0, ctypes.byref(enabled), 0):
                return bool(enabled.value)
        except (AttributeError, OSError):
            pass
    return True
