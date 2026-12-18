"""Device-level System Configuration page modeled on Armoury Crate."""

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Gio, GObject, Gtk

from components.widgets import adaptive_pair, label, section_header


class SystemConfigurationPage:
    _CARDS = (
        ("Win Key", "keyboard-windows-symbolic", "Windows key behavior", False),
        ("ROG Key", "starred-symbolic", "Dedicated hardware key", False),
        ("Normal Function key", "keyboard-symbolic", "F1–F12 keys use their normal function", False),
        ("Touch Pad", "input-touchpad-symbolic", "Enable or disable the touchpad", True),
        ("Boot Up Sound", "audio-speakers-symbolic", "Startup sound", False),
        ("Modern Standby Assistant", "weather-clear-night-symbolic", "Suspend and battery behavior", False),
        ("Panel Power Saver", "video-display-symbolic", "Lower display refresh rate on battery", False),
        ("Power mode synchronization", "power-profile-balanced-symbolic", "Sync desktop power mode with ASUS profile", False),
    )

    def _tab(self, title, destination, selected=False):
        button = Gtk.Button(label=title)
        button.add_css_class("system-config-tab")
        if selected:
            button.add_css_class("selected")
        button.connect("clicked", self._on_tab_clicked, destination)
        return button

    def _on_tab_clicked(self, _button, destination):
        self.system_config_stack.set_visible_child_name(destination)
        if destination == "gpu":
            self.refresh_gpu_state()
        elif destination == "lighting" and not self.jobs.busy("brightness"):
            self.refresh_lighting_state()
        for name, button in self.system_config_tabs.items():
            button.remove_css_class("selected")
            if name == destination:
                button.add_css_class("selected")

    def _config_card(self, title, icon_name, description, supported):
        row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=14)
        row.add_css_class("control-row")
        icon = Gtk.Image.new_from_icon_name(icon_name)
        icon.set_pixel_size(22)
        row.append(icon)
        copy = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=3, hexpand=True)
        copy.append(label(title, "control-title"))
        copy.append(label(description, "section-copy"))
        row.append(copy)
        if supported:
            source = Gio.SettingsSchemaSource.get_default()
            schema = source.lookup("org.gnome.desktop.peripherals.touchpad", True) if source else None
            if schema and schema.has_key("send-events"):
                self.touchpad = Gio.Settings.new_full(schema, None, None)
                switch = Gtk.Switch(valign=Gtk.Align.CENTER)
                switch.set_tooltip_text("Enable or disable the touchpad")
                switch.set_active(self.touchpad.get_string("send-events") != "disabled")
                switch.set_sensitive(self.touchpad.is_writable("send-events"))
                switch.connect("state-set", self._change_touchpad)
                row.append(switch)
                row.add_css_class("input-control")
                return row
        row.add_css_class("inactive-control")
        row.append(label("Unavailable", "section-copy"))
        return row

    def _change_touchpad(self, switch, enabled):
        if not self.touchpad.set_string("send-events", "enabled" if enabled else "disabled"):
            switch.set_active(switch.get_state())
            self.toast("Could not change the touchpad setting")
            return True
        return False

    def _settings_shortcut(self, destination, icon, title, subtitle, source):
        button = Gtk.Button()
        button.add_css_class("control-button")
        button.add_css_class("shortcut-" + destination)
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=9)
        heading = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        glyph = Gtk.Image.new_from_icon_name(icon)
        glyph.set_pixel_size(24)
        heading.append(glyph)
        heading.append(label(title, "control-title"))
        heading.append(Gtk.Box(hexpand=True))
        heading.append(Gtk.Image.new_from_icon_name("go-next-symbolic"))
        box.add_css_class("shortcut-copy")
        box.append(heading)
        box.append(label(subtitle, "section-copy"))
        value = label("", "shortcut-value")
        source.bind_property("label", value, "label", GObject.BindingFlags.SYNC_CREATE)
        box.append(value)
        button.set_child(box)
        button.connect("clicked", self._on_tab_clicked, destination)
        return button

    def build_system_configuration(self):
        outer = Gtk.ScrolledWindow(vexpand=True)
        outer.add_css_class("main-content")
        content = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        content.add_css_class("section-body")
        outer.set_child(content)
        content.append(section_header("preferences-system-symbolic", "System Configuration",
                                      "Manage laptop controls, graphics and keyboard lighting."))
        tabs = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=4)
        tabs.add_css_class("system-config-tabs")
        self.system_config_tabs = {}
        for title, destination in (("Controls", "system"), ("GPU Performance", "gpu"), ("Aura Lighting", "lighting")):
            tab = self._tab(title, destination, destination == "system")
            tabs.append(tab)
            self.system_config_tabs[destination] = tab
        content.append(tabs)
        self.system_config_stack = Gtk.Stack(transition_type=Gtk.StackTransitionType.CROSSFADE,
                                             transition_duration=140)
        self.system_config_stack.set_vhomogeneous(False)
        self.system_config_stack.set_hhomogeneous(False)
        controls = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        gpu = self.build_gpu(outer)
        lighting = self.build_lighting(outer)
        graphics_link = self._settings_shortcut("gpu", "video-display-symbolic", "Graphics",
                                                "Choose a GPU mode for your workload.", self.gpu_current_badge)
        lighting_link = self._settings_shortcut("lighting", "input-keyboard-symbolic", "Keyboard",
                                                "Set Aura effects, colours and brightness.", self.selected_effect_title)
        graphics_link.set_hexpand(True)
        lighting_link.set_hexpand(True)
        controls.append(adaptive_pair(outer, graphics_link, lighting_link, 620))
        controls.append(label("Input devices", "control-title"))
        unavailable = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        for card in self._CARDS:
            target = controls if card[-1] else unavailable
            target.append(self._config_card(*card))
        unavailable.append(self._config_card("Slash Lighting", "display-brightness-symbolic",
                                             "No Slash light bar control is available.", False))
        details = Gtk.Expander(label="Unavailable controls")
        details.add_css_class("unavailable-controls")
        details.set_child(unavailable)
        controls.append(details)
        self.system_config_stack.add_named(controls, "system")
        self.system_config_stack.add_named(gpu, "gpu")
        self.system_config_stack.add_named(lighting, "lighting")
        content.append(self.system_config_stack)
        return outer
