#!/usr/bin/env python3
"""
Transparent Maker - Control opacity of any Windows application window
Author: Transparent Maker
Description: A GUI application to make any window transparent by adjusting its opacity
"""

import tkinter as tk
from tkinter import ttk, messagebox
import ctypes
from ctypes import wintypes
import threading
import time

# Windows API constants
GWL_EXSTYLE = -20
WS_EX_LAYERED = 0x00080000
WS_EX_TRANSPARENT = 0x00000020
LWA_ALPHA = 0x00000002
LWA_COLORKEY = 0x00000001

# Window enumeration
EnumWindows = ctypes.windll.user32.EnumWindows
EnumWindowsProc = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_int, ctypes.c_int)
GetWindowText = ctypes.windll.user32.GetWindowTextW
GetWindowTextLength = ctypes.windll.user32.GetWindowTextLengthW
IsWindowVisible = ctypes.windll.user32.IsWindowVisible
GetWindowLong = ctypes.windll.user32.GetWindowLongW
SetWindowLong = ctypes.windll.user32.SetWindowLongW
SetLayeredWindowAttributes = ctypes.windll.user32.SetLayeredWindowAttributes
GetLayeredWindowAttributes = ctypes.windll.user32.GetLayeredWindowAttributes
GetWindowThreadProcessId = ctypes.windll.user32.GetWindowThreadProcessId
GetWindowRect = ctypes.windll.user32.GetWindowRect
IsIconic = ctypes.windll.user32.IsIconic

# Process handling
OpenProcess = ctypes.windll.kernel32.OpenProcess
CloseHandle = ctypes.windll.kernel32.CloseHandle
PROCESS_QUERY_INFORMATION = 0x0400
PROCESS_VM_READ = 0x0010

# For getting process name
import psutil


class TransparentMaker:
    def __init__(self, root):
        self.root = root
        self.root.title("Transparent Maker - Window Opacity Controller")
        self.root.geometry("800x600")
        self.root.minsize(600, 500)

        # Store window data
        self.windows_data = []
        self.selected_hwnd = None
        self.original_opacity = {}
        self.monitoring = False

        # Setup UI
        self.setup_ui()
        self.refresh_windows()

        # Auto-refresh timer
        self.auto_refresh()

    def setup_ui(self):
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Title
        title_label = ttk.Label(main_frame, text="Transparent Maker", font=("Segoe UI", 18, "bold"))
        title_label.pack(pady=(0, 5))

        subtitle_label = ttk.Label(main_frame, text="Control opacity of any running application window", font=("Segoe UI", 10))
        subtitle_label.pack(pady=(0, 15))

        # Toolbar frame
        toolbar_frame = ttk.Frame(main_frame)
        toolbar_frame.pack(fill=tk.X, pady=(0, 10))

        # Search frame
        search_frame = ttk.Frame(toolbar_frame)
        search_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)

        ttk.Label(search_frame, text="Search:").pack(side=tk.LEFT, padx=(0, 5))
        self.search_var = tk.StringVar()
        self.search_var.trace_add('write', self.filter_windows)
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var, width=30)
        search_entry.pack(side=tk.LEFT, padx=(0, 10))

        # Buttons
        ttk.Button(toolbar_frame, text="🔄 Refresh", command=self.refresh_windows).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar_frame, text="⚡ Auto-Refresh", command=self.toggle_auto_refresh).pack(side=tk.LEFT, padx=2)

        # Window list frame
        list_frame = ttk.LabelFrame(main_frame, text="Running Windows", padding="5")
        list_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        # Treeview for window list
        columns = ("Title", "Process", "Handle", "Current Opacity")
        self.tree = ttk.Treeview(list_frame, columns=columns, show="headings", selectmode="browse")

        # Define columns
        self.tree.heading("Title", text="Window Title")
        self.tree.heading("Process", text="Process Name")
        self.tree.heading("Handle", text="Handle (HWND)")
        self.tree.heading("Current Opacity", text="Opacity")

        self.tree.column("Title", width=250, minwidth=150)
        self.tree.column("Process", width=150, minwidth=100)
        self.tree.column("Handle", width=100, minwidth=80)
        self.tree.column("Current Opacity", width=100, minwidth=80)

        # Scrollbars
        vsb = ttk.Scrollbar(list_frame, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(list_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")

        list_frame.grid_rowconfigure(0, weight=1)
        list_frame.grid_columnconfigure(0, weight=1)

        # Bind selection event
        self.tree.bind("<<TreeviewSelect>>", self.on_window_select)
        self.tree.bind("<Double-1>", self.on_window_double_click)

        # Control panel frame
        control_frame = ttk.LabelFrame(main_frame, text="Opacity Controls", padding="10")
        control_frame.pack(fill=tk.X, pady=(0, 10))

        # Selected window info
        self.selected_label = ttk.Label(control_frame, text="No window selected", font=("Segoe UI", 10, "bold"))
        self.selected_label.pack(pady=(0, 10))

        # Opacity slider frame
        slider_frame = ttk.Frame(control_frame)
        slider_frame.pack(fill=tk.X, pady=5)

        ttk.Label(slider_frame, text="Opacity:").pack(side=tk.LEFT, padx=(0, 10))

        self.opacity_var = tk.IntVar(value=100)
        self.opacity_scale = ttk.Scale(
            slider_frame,
            from_=0,
            to=100,
            orient=tk.HORIZONTAL,
            variable=self.opacity_var,
            command=self.on_opacity_change
        )
        self.opacity_scale.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))

        self.opacity_value_label = ttk.Label(slider_frame, text="100%", font=("Segoe UI", 10, "bold"), width=6)
        self.opacity_value_label.pack(side=tk.LEFT)

        # Quick opacity buttons
        quick_frame = ttk.Frame(control_frame)
        quick_frame.pack(fill=tk.X, pady=10)

        ttk.Label(quick_frame, text="Quick Set:").pack(side=tk.LEFT, padx=(0, 10))

        for val, label in [(100, "100%"), (75, "75%"), (50, "50%"), (25, "25%"), (10, "10%"), (0, "0% (Invisible)")]:
            btn = ttk.Button(quick_frame, text=label, width=12,
                           command=lambda v=val: self.set_opacity(v))
            btn.pack(side=tk.LEFT, padx=2)

        # Action buttons
        action_frame = ttk.Frame(control_frame)
        action_frame.pack(fill=tk.X, pady=5)

        ttk.Button(action_frame, text="Apply Opacity", command=self.apply_opacity,
                  style="Accent.TButton").pack(side=tk.LEFT, padx=5)
        ttk.Button(action_frame, text="Reset to Original", command=self.reset_opacity).pack(side=tk.LEFT, padx=5)
        ttk.Button(action_frame, text="Make Click-Through", command=self.toggle_click_through).pack(side=tk.LEFT, padx=5)

        # Status bar
        self.status_var = tk.StringVar(value="Ready")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var, relief="sunken", anchor="w")
        status_bar.pack(fill=tk.X, pady=(5, 0))

        # Configure style
        style = ttk.Style()
        style.configure("Accent.TButton", font=("Segoe UI", 10, "bold"))

    def enum_windows_callback(self, hwnd, lParam):
        """Callback for EnumWindows"""
        if not IsWindowVisible(hwnd):
            return True

        # Skip minimized windows
        if IsIconic(hwnd):
            return True

        # Get window title
        length = GetWindowTextLength(hwnd)
        if length == 0:
            return True

        buff = ctypes.create_unicode_buffer(length + 1)
        GetWindowText(hwnd, buff, length + 1)
        title = buff.value

        # Skip empty titles
        if not title.strip():
            return True

        # Get process ID and name
        pid = wintypes.DWORD()
        GetWindowThreadProcessId(hwnd, ctypes.byref(pid))

        try:
            process = psutil.Process(pid.value)
            process_name = process.name()
        except:
            process_name = f"PID: {pid.value}"

        # Get current opacity
        current_opacity = self.get_window_opacity(hwnd)

        # Store window data
        self.windows_data.append({
            'hwnd': hwnd,
            'title': title,
            'process': process_name,
            'pid': pid.value,
            'opacity': current_opacity
        })

        return True

    def get_window_opacity(self, hwnd):
        """Get current window opacity (0-255)"""
        ex_style = GetWindowLong(hwnd, GWL_EXSTYLE)
        if not (ex_style & WS_EX_LAYERED):
            return 255  # Not layered = fully opaque

        alpha = wintypes.BYTE()
        flags = wintypes.DWORD()
        if GetLayeredWindowAttributes(hwnd, None, ctypes.byref(alpha), ctypes.byref(flags)):
            if flags.value & LWA_ALPHA:
                return alpha.value
        return 255

    def set_window_opacity(self, hwnd, opacity_percent):
        """Set window opacity (0-100%)"""
        opacity = int(opacity_percent * 2.55)  # Convert to 0-255

        # Get current extended style
        ex_style = GetWindowLong(hwnd, GWL_EXSTYLE)

        # Add WS_EX_LAYERED if not present
        if not (ex_style & WS_EX_LAYERED):
            SetWindowLong(hwnd, GWL_EXSTYLE, ex_style | WS_EX_LAYERED)

        # Set layered window attributes
        result = SetLayeredWindowAttributes(hwnd, 0, opacity, LWA_ALPHA)
        return result != 0

    def toggle_click_through(self):
        """Toggle click-through mode (WS_EX_TRANSPARENT)"""
        if not self.selected_hwnd:
            messagebox.showwarning("No Selection", "Please select a window first")
            return

        ex_style = GetWindowLong(self.selected_hwnd, GWL_EXSTYLE)

        if ex_style & WS_EX_TRANSPARENT:
            # Remove click-through
            SetWindowLong(self.selected_hwnd, GWL_EXSTYLE, ex_style & ~WS_EX_TRANSPARENT)
            self.status_var.set("Click-through disabled")
        else:
            # Add click-through (requires WS_EX_LAYERED)
            if not (ex_style & WS_EX_LAYERED):
                SetWindowLong(self.selected_hwnd, GWL_EXSTYLE, ex_style | WS_EX_LAYERED)
            SetWindowLong(self.selected_hwnd, GWL_EXSTYLE, ex_style | WS_EX_TRANSPARENT)
            self.status_var.set("Click-through enabled - window will pass clicks through")

    def refresh_windows(self):
        """Refresh the window list"""
        self.windows_data = []
        EnumWindows(EnumWindowsProc(self.enum_windows_callback), 0)
        self.update_tree()
        self.status_var.set(f"Found {len(self.windows_data)} windows")

    def update_tree(self):
        """Update the treeview with current window data"""
        # Save current selection
        selected_items = self.tree.selection()
        selected_hwnd = None
        if selected_items:
            item = self.tree.item(selected_items[0])
            selected_hwnd = int(item['values'][2])

        # Clear tree
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Apply filter
        search_text = self.search_var.get().lower()

        for win in self.windows_data:
            if search_text and search_text not in win['title'].lower() and search_text not in win['process'].lower():
                continue

            opacity_percent = int(win['opacity'] / 2.55)
            opacity_str = f"{opacity_percent}%"

            item_id = self.tree.insert("", "end", values=(
                win['title'][:100],
                win['process'],
                win['hwnd'],
                opacity_str
            ))

            # Restore selection
            if win['hwnd'] == selected_hwnd:
                self.tree.selection_set(item_id)
                self.tree.see(item_id)

    def filter_windows(self, *args):
        """Filter windows based on search text"""
        self.update_tree()

    def on_window_select(self, event):
        """Handle window selection"""
        selection = self.tree.selection()
        if not selection:
            return

        item = self.tree.item(selection[0])
        values = item['values']

        self.selected_hwnd = int(values[2])
        title = values[0]
        process = values[1]
        current_opacity = values[3]

        self.selected_label.config(text=f"Selected: {title} ({process})")
        self.opacity_var.set(int(current_opacity.replace('%', '')))
        self.opacity_value_label.config(text=current_opacity)

        # Store original opacity if not already stored
        if self.selected_hwnd not in self.original_opacity:
            self.original_opacity[self.selected_hwnd] = int(current_opacity.replace('%', ''))

    def on_window_double_click(self, event):
        """Handle double-click on window"""
        self.apply_opacity()

    def on_opacity_change(self, value):
        """Handle opacity slider change"""
        opacity = int(float(value))
        self.opacity_value_label.config(text=f"{opacity}%")

    def set_opacity(self, value):
        """Set opacity to specific value"""
        self.opacity_var.set(value)
        self.opacity_value_label.config(text=f"{value}%")
        self.apply_opacity()

    def apply_opacity(self):
        """Apply current opacity to selected window"""
        if not self.selected_hwnd:
            messagebox.showwarning("No Selection", "Please select a window first")
            return

        opacity = self.opacity_var.get()
        success = self.set_window_opacity(self.selected_hwnd, opacity)

        if success:
            # Update stored data
            for win in self.windows_data:
                if win['hwnd'] == self.selected_hwnd:
                    win['opacity'] = int(opacity * 2.55)
                    break

            self.update_tree()
            self.status_var.set(f"Opacity set to {opacity}%")
        else:
            messagebox.showerror("Error", "Failed to set opacity. Try running as administrator.")

    def reset_opacity(self):
        """Reset window to original opacity"""
        if not self.selected_hwnd:
            messagebox.showwarning("No Selection", "Please select a window first")
            return

        if self.selected_hwnd in self.original_opacity:
            original = self.original_opacity[self.selected_hwnd]
            self.opacity_var.set(original)
            self.opacity_value_label.config(text=f"{original}%")
            self.apply_opacity()
            self.status_var.set(f"Reset to original opacity: {original}%")
        else:
            # Default to 100%
            self.opacity_var.set(100)
            self.opacity_value_label.config(text="100%")
            self.apply_opacity()
            self.status_var.set("Reset to 100% (default)")

    def toggle_auto_refresh(self):
        """Toggle auto-refresh"""
        self.monitoring = not self.monitoring
        self.status_var.set(f"Auto-refresh {'enabled' if self.monitoring else 'disabled'}")

    def auto_refresh(self):
        """Auto-refresh window list periodically"""
        if self.monitoring:
            self.refresh_windows()
        self.root.after(3000, self.auto_refresh)  # Every 3 seconds


def main():
    # Check if running as admin
    try:
        is_admin = ctypes.windll.shell32.IsUserAnAdmin()
    except:
        is_admin = False

    root = tk.Tk()

    # Set app icon if available
    try:
        root.iconbitmap(default='')
    except:
        pass

    app = TransparentMaker(root)

    if not is_admin:
        messagebox.showwarning(
            "Administrator Rights Recommended",
            "For best results, run this application as Administrator.\n"
            "Some windows may not allow opacity changes without admin rights."
        )

    root.mainloop()


if __name__ == "__main__":
    main()