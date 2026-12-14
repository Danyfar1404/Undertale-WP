"""Check the form without showing a window or creating a certificate."""
import tkinter as tk
from unittest.mock import patch
import builder

original = tk.Tk
def hidden_root():
    root = original()
    root.withdraw()
    return root

def check_form(root):
    root.update_idletasks()
    def descendants(w):
        for child in w.winfo_children():
            yield child
            yield from descendants(child)
    widgets = list(descendants(root))
    masked = [w for w in widgets if isinstance(w, tk.Entry) and w.cget('show') == '*']
    assert len(masked) == 2, 'Password and confirmation must be masked'
    assert any(isinstance(w, tk.Checkbutton) and root.getvar(w.cget('variable')) == 1 for w in widgets)
    root.destroy()

with patch.object(tk, 'Tk', hidden_root), patch.object(original, 'mainloop', check_form):
    builder.gui()
print('PASS: signing form, default sign option, and masked password inputs.')
