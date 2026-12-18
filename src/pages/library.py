"""Desktop launchers and locally saved operating-mode presets."""
from gi.repository import Gio, GLib, Gtk

from components.widgets import label, screen, action, panel, clear_children
from config import PROFILE_IDS
from hardware.asus import command


def discover():
    entries = []
    for app in Gio.AppInfo.get_all():
        if not app.get_id() or not app.should_show():
            continue
        categories = getattr(app, "get_categories", lambda: "")() or ""
        entries.append((app, "Game" in categories.split(";")))
    return sorted(entries, key=lambda item: item[0].get_display_name().casefold())


class LibraryPages:
    def save_preferences(self):
        try:
            self.prefs.save()
        except OSError as exc:
            self.toast(f"Changes are temporary. {exc}")

    def build_library(self):
        outer, box = screen("applications-games-symbolic", "Game Library",
                            "Launch installed games and apps with a linked scenario.")
        tools = Gtk.Box(spacing=10)
        self.library_query = Gtk.SearchEntry(hexpand=True)
        self.library_query.set_property("placeholder-text", "Search installed apps")
        self.library_filter = Gtk.DropDown.new_from_strings(["Games & pinned", "All apps", "Pinned"])
        tools.append(self.library_query)
        tools.append(self.library_filter)
        tools.append(action("Rescan", self.scan_apps))
        box.append(tools)
        self.library_message = label("", "section-copy")
        box.append(self.library_message)
        self.games = Gtk.FlowBox(selection_mode=Gtk.SelectionMode.NONE, homogeneous=True,
                                 column_spacing=8, row_spacing=8, min_children_per_line=1,
                                 max_children_per_line=5, valign=Gtk.Align.START)
        box.append(self.games)
        self.more_apps = action("Show more", self.show_more)
        self.more_apps.set_visible(False)
        box.append(self.more_apps)
        self.apps = None
        self.library_query.connect("search-changed", self.render_library)
        self.library_filter.connect("notify::selected", self.render_library)
        return outer

    def scan_apps(self, *_):
        self.library_message.set_text("Scanning desktop launchers…")
        self.jobs.submit("application scan", discover, self.apps_ready, periodic=True)

    def apps_ready(self, apps):
        self.apps = apps
        self.render_library()

    def show_more(self, *_):
        self.render_library(limit=self.library_limit + 24)

    def render_library(self, *_, limit=24):
        if self.apps is None:
            return
        self.library_limit = limit
        query = self.library_query.get_text().strip().casefold()
        group = self.library_filter.get_selected()
        pins = self.prefs.pins
        matches = [(app, game) for app, game in self.apps
                   if (group == 1 or app.get_id() in pins or (group == 0 and game))
                   and query in app.get_display_name().casefold()]
        clear_children(self.games)
        self.more_apps.set_visible(len(matches) > limit)
        self.library_message.set_text(
            f"{len(matches)} available  ·  Profiles apply when launched here and stay active until changed."
            if matches else "No matching apps. Choose All apps to find and pin a launcher.")
        for app, game in matches[:limit]:
            key = app.get_id()
            tile = panel()
            tile.set_size_request(212, -1)
            top = Gtk.Box(spacing=8)
            top.append(label("GAME" if game else "APPLICATION", "kicker"))
            top.append(Gtk.Box(hexpand=True))
            top.append(action("Unpin" if key in pins else "Pin", self.pin_app, key))
            tile.append(top)
            icon = Gtk.Image.new_from_gicon(app.get_icon()) if app.get_icon() else Gtk.Image.new_from_icon_name("application-x-executable-symbolic")
            icon.set_pixel_size(58)
            tile.append(icon)
            title = label(app.get_display_name(), "control-title")
            title.set_wrap(False)
            title.set_max_width_chars(21)
            title.set_ellipsize(3)
            title.set_tooltip_text(app.get_display_name())
            tile.append(title)
            names = [None, *self.prefs.profiles]
            profile = Gtk.DropDown.new_from_strings(["No profile", *names[1:]])
            profile.set_selected(names.index(self.prefs.links.get(key)))
            profile.connect("notify::selected", self.link_app, key, names)
            tile.append(profile)
            tile.append(action("Play" if game else "Launch", self.launch_app, app, primary=True))
            self.games.insert(tile, -1)

    def pin_app(self, _, key):
        self.prefs.pins.symmetric_difference_update({key})
        self.save_preferences()
        self.render_library(limit=self.library_limit)

    def link_app(self, selector, _, key, names):
        index = selector.get_selected()
        if index >= len(names):
            return
        if index:
            self.prefs.links[key] = names[index]
        else:
            self.prefs.links.pop(key, None)
        self.save_preferences()

    def launch_app(self, _, app):
        name = self.prefs.links.get(app.get_id())
        if name:
            self.run_scenario(None, name, app)
        else:
            self.open_launcher(app)

    def open_launcher(self, app):
        try:
            if not app.launch([], None):
                self.toast("The desktop could not launch this app.")
        except GLib.Error as exc:
            self.toast(f"Launch failed: {exc}")

    def build_scenarios(self):
        outer, box = screen("preferences-system-symbolic", "Scenario Profiles",
                            "Pair a performance mode with keyboard brightness. Link a profile in Game Library.")
        edit = panel()
        edit.append(label("Create or update a profile", "control-title"))
        self.scenario_name = Gtk.Entry(placeholder_text="Profile name", max_length=40)
        edit.append(self.scenario_name)
        row = Gtk.Box(spacing=10)
        self.scenario_mode = Gtk.DropDown.new_from_strings(list(PROFILE_IDS))
        self.scenario_mode.set_selected(1)
        self.scenario_light = Gtk.DropDown.new_from_strings(["Off", "Low", "Medium", "High"])
        self.scenario_light.set_selected(2)
        for title, selector in (("OPERATING MODE", self.scenario_mode), ("KEYBOARD", self.scenario_light)):
            field = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6, hexpand=True)
            field.append(label(title, "kicker"))
            field.append(selector)
            row.append(field)
        save = action("Save profile", self.save_scenario, primary=True)
        save.set_valign(Gtk.Align.END)
        row.append(save)
        edit.append(row)
        edit.append(label("Saving an existing name updates its settings for every linked app.", "section-copy"))
        box.append(edit)
        self.scenario_list = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        box.append(self.scenario_list)
        self.render_scenarios()
        return outer

    def render_scenarios(self):
        clear_children(self.scenario_list)
        for name, (mode, brightness) in self.prefs.profiles.items():
            card = panel()
            row = Gtk.Box(spacing=8)
            title = label(name, "control-title")
            title.set_hexpand(True)
            row.append(title)
            row.append(action("Edit", self.edit_scenario, name))
            row.append(action("Delete", self.delete_scenario, name))
            row.append(action("Apply", self.run_scenario, name, primary=True))
            card.append(row)
            count = list(self.prefs.links.values()).count(name)
            card.append(label(f"{mode}   /   Keyboard {brightness} of 3   /   Linked apps {count}", "section-copy"))
            self.scenario_list.append(card)

    def save_scenario(self, *_):
        name = self.scenario_name.get_text().strip()
        if not name:
            self.toast("Enter a profile name.")
            return
        self.prefs.profiles[name] = [list(PROFILE_IDS)[self.scenario_mode.get_selected()],
                                     self.scenario_light.get_selected()]
        self.save_preferences()
        self.render_scenarios()
        if not self.prefs.error:
            self.toast(f"Profile updated · {name}")
        self.scenario_name.set_text("")

    def edit_scenario(self, _, name):
        mode, brightness = self.prefs.profiles[name]
        self.scenario_name.set_text(name)
        self.scenario_mode.set_selected(list(PROFILE_IDS).index(mode))
        self.scenario_light.set_selected(brightness)
        self.scenario_name.grab_focus()

    def delete_scenario(self, button, name):
        if button.get_label() != "Confirm delete":
            button.set_label("Confirm delete")
            return
        self.prefs.remove(name)
        self.save_preferences()
        self.render_scenarios()

    def run_scenario(self, _, name, app=None):
        if any(self.jobs.busy(key) for key in ("scenario", "profile", "brightness")):
            self.toast("A profile change is in progress. Try again shortly.")
            return
        mode, brightness = self.prefs.profiles[name]
        level = ("off", "low", "med", "high")[brightness]

        def apply():
            ok, error = self._set_profile(mode)
            light = command(["asusctl", "leds", "set", level]) if ok else None
            return ok, error, light

        def finish(result):
            ok, error, light = result
            if not ok:
                self.toast(f"Profile failed. {error or 'Check ASUS services.'}")
                return
            self._profile_applied(mode, (True, ""))
            self._finish_brightness(level, brightness, light)
            if app:
                self.open_launcher(app)

        self.cancel_profile_check()
        self.toast(f"Applying {name}…")
        self.jobs.submit("scenario", apply, finish)
