"""Linux display, sound, service and desktop integration."""
import platform
import re
import shutil

from gi.repository import Gdk, Gio, GLib, Gtk

from components.widgets import action, clear_children, label, panel, screen
from config import TELEMETRY_REFRESH_SECONDS
from hardware.asus import command
from preferences import BUILD, INTERVALS, RELEASES, release_status


def row(title, detail, control):
    group = Gtk.Box(spacing=14)
    copy = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4, hexpand=True)
    copy.append(label(title, "control-title"))
    copy.append(label(detail, "section-copy"))
    group.append(copy)
    control.set_valign(Gtk.Align.CENTER)
    group.append(control)
    group.add_css_class("suite-row")
    return group


def sound_state():
    result = command(["wpctl", "get-volume", "@DEFAULT_AUDIO_SINK@"], timeout=3)
    match = re.search(r"Volume:\s*([0-9]+(?:\.[0-9]+)?)", result.stdout or "")
    if result.returncode or not match:
        return None
    return round(float(match.group(1)) * 100), "MUTED" in result.stdout


def service_status():
    info = {}
    for tool, service in (("asusctl", "asusd"), ("supergfxctl", "supergfxd")):
        result = command([tool, "--version"], timeout=3)
        version = (result.stdout or "").strip().splitlines()
        status = command(["systemctl", "is-active", service], timeout=3)
        info[tool] = (version[0][:80] if version and result.returncode == 0 else
                      "Version unavailable" if shutil.which(tool) else "Not installed",
                      (status.stdout or "").strip() or "Unknown")
    return info


class Utilities:
    def open_panel(self, _, panel_name):
        choices = {
            "display": (["gnome-control-center", "display"], ["systemsettings", "kcm_kscreen"], ["xfce4-display-settings"]),
            "sound": (["gnome-control-center", "sound"], ["systemsettings", "kcm_pulseaudio"], ["pavucontrol"]),
            "color": (["gnome-control-center", "color"], ["systemsettings", "kcm_colord"]),
        }
        for args in choices[panel_name]:
            if shutil.which(args[0]):
                try:
                    Gio.Subprocess.new(args, Gio.SubprocessFlags.NONE)
                    return
                except GLib.Error:
                    continue
        self.toast("Open this control in your desktop settings.")

    def build_display(self):
        outer, box = screen("video-display-symbolic", "Display Settings",
                            "Connected monitors, desktop scaling and colour management.")
        self.monitors = panel()
        box.append(self.monitors)
        tools = panel()
        tools.append(row("Resolution and refresh rate", "Choose a display mode in desktop settings.",
                         action("Displays", self.open_panel, "display")))
        tools.append(row("Colour profiles", "Manage ICC profiles for compatible displays.",
                         action("Colour settings", self.open_panel, "color")))
        box.append(tools)
        return outer

    def refresh_displays(self):
        clear_children(self.monitors)
        displays = Gdk.Display.get_default().get_monitors()
        for i in range(displays.get_n_items()):
            item = displays.get_item(i)
            bounds = item.get_geometry()
            hz = item.get_refresh_rate() / 1000
            rate = f"{hz:g} Hz" if hz else "Rate unavailable"
            name = item.get_model() or f"Display {i + 1}"
            detail = f"{bounds.width} × {bounds.height} logical pixels   /   GTK scale {item.get_scale_factor()}×"
            self.monitors.append(row(name, detail, label(rate, "readout")))
        if not displays.get_n_items():
            self.monitors.append(label("No displays reported by GTK.", "section-copy"))

    def build_audio(self):
        outer, box = screen("audio-volume-high-symbolic", "Audio",
                            "Control the default PipeWire output and manage desktop audio devices.")
        card = panel()
        self.volume_label = label("Checking output…", "readout")
        self.mute = action("Mute", self.audio_write, "set-mute", "toggle")
        card.append(row("Output volume", "Default playback device", self.volume_label))
        self.volume = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0, 100, 1)
        self.volume.set_draw_value(False)
        self.volume.add_css_class("ac-slider")
        self.volume.connect("value-changed", self.adjust_volume)
        card.append(self.volume)
        self.audio_apply = action("Apply volume", self.apply_volume, primary=True)
        buttons = Gtk.Box(spacing=10)
        buttons.append(self.mute)
        buttons.append(self.audio_apply)
        card.append(buttons)
        box.append(card)
        devices = panel()
        devices.append(row("Inputs and outputs", "Select headphones, speakers or a microphone.",
                           action("Sound settings", self.open_panel, "sound")))
        box.append(devices)
        self.show_volume(None)
        return outer

    def adjust_volume(self, scale):
        self.volume_label.set_text(f"{round(scale.get_value())}% selected")

    def apply_volume(self, button):
        self.audio_write(button, "set-volume", f"{round(self.volume.get_value())}%")

    def audio_write(self, _, verb, value):
        def update():
            result = command(["wpctl", verb, "@DEFAULT_AUDIO_SINK@", value], timeout=3)
            return result.returncode, sound_state()

        def done(result):
            code, state = result
            self.show_volume(state)
            if code:
                self.toast("Could not change the audio output.")

        self.jobs.submit("audio change", update, done, periodic=True)

    def show_volume(self, state):
        for widget in (self.volume, self.audio_apply, self.mute):
            widget.set_sensitive(state is not None)
        if state is None:
            self.volume_label.set_text("No wpctl output available")
            return
        percent, muted = state
        self.volume.set_value(min(100, percent))
        self.volume_label.set_text(f"{percent}%" + (" · Muted" if muted else ""))
        self.mute.set_label("Unmute" if muted else "Mute")

    def build_updates(self):
        outer, box = screen("software-update-available-symbolic", "Update Center",
                            "Check application releases and inspect the ASUS services on this laptop.")
        card = panel()
        card.append(row("Armoury Crate Linux", f"Source version {BUILD}",
                        action("Check for updates", self.check_updates, primary=True)))
        self.release_text = label("Checks GitHub on request. Updates are installed manually.", "section-copy")
        card.append(self.release_text)
        link = Gtk.LinkButton.new_with_label(RELEASES, "View releases on GitHub")
        link.set_halign(Gtk.Align.START)
        card.append(link)
        box.append(card)
        self.services = panel()
        self.services.append(label("Checking services…", "section-copy"))
        box.append(self.services)
        return outer

    def check_updates(self, *_):
        self.release_text.set_text("Checking GitHub…")
        self.jobs.submit("release check", release_status, self.release_text.set_text, periodic=True)

    def show_services(self, services):
        clear_children(self.services)
        self.services.append(label("SYSTEM SERVICES", "kicker"))
        for name, (version, status) in services.items():
            self.services.append(row(name, version, label(status, "control-state-text")))
        self.services.append(label("Manage service packages with your distribution’s package manager.", "section-copy"))

    def build_settings(self):
        outer, box = screen("preferences-system-symbolic", "Settings",
                            "Set your startup preferences and inspect this installation.")
        card = panel()
        expanded = Gtk.Switch()
        expanded.set_active(self.prefs.expanded)
        expanded.connect("notify::active", self.set_expanded)
        card.append(row("Expanded navigation", "Show page names on startup.", expanded))
        options = ["Default"] + [f"{n} s" for n in INTERVALS]
        interval = Gtk.DropDown.new_from_strings(options)
        interval.set_selected((None, *INTERVALS).index(self.prefs.interval))
        interval.connect("notify::selected", self.change_interval)
        card.append(row("Dashboard refresh", "Longer intervals reduce background work.", interval))
        box.append(card)
        about = panel()
        about.append(label("ABOUT", "kicker"))
        about.append(row("Armoury Crate Linux", "Unofficial community project for ASUS laptops.",
                         label(BUILD, "control-state-text")))
        about.append(row("Linux kernel", platform.machine(), label(platform.release(), "section-copy")))
        about.append(row("GTK", "Desktop interface", label(f"{Gtk.get_major_version()}.{Gtk.get_minor_version()}", "section-copy")))
        box.append(about)
        return outer

    def set_expanded(self, switch, _):
        self.prefs.expanded = switch.get_active()
        self.sidebar_menu_button.set_active(not self.prefs.expanded)
        self.save_preferences()

    def change_interval(self, selector, _):
        self.prefs.interval = (None, *INTERVALS)[selector.get_selected()]
        self.save_preferences()
        GLib.source_remove(self.telemetry_timer_id)
        self.start_status_timer()

    def start_status_timer(self):
        seconds = self.prefs.interval or max(1, round(TELEMETRY_REFRESH_SECONDS))
        self.telemetry_timer_id = GLib.timeout_add_seconds(seconds, self.refresh_timer)
        self.status_footer.set_text(f"Live status · {seconds} s")

    def visit_page(self, name, rescan=False):
        if name == "library":
            if self.apps is None or rescan:
                self.scan_apps()
            else:
                self.render_library()
        elif name == "display":
            self.refresh_displays()
        elif name == "audio":
            self.jobs.submit("audio status", sound_state, self.show_volume, periodic=True)
        elif name == "updates":
            self.jobs.submit("service status", service_status, self.show_services, periodic=True)
