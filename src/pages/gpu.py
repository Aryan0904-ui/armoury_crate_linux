"""GPU mode selection through ASUS firmware controls or supergfxctl."""
import math
import json
import os
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, GLib, Gtk

from components.widgets import asus_image, label
from hardware.asus import command
from hardware.system import pretty_product_name, text


_gpu_switch_executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix="gpu-switch")


GPU_PENDING_PATH = os.path.join(GLib.get_user_config_dir(), "armoury-crate", "gpu-mode-pending.json")
GPU_MODE_CARDS = (
    ("Ultimate", "Ultimate", "Use the discrete GPU for demanding games and low display latency.", "bolt-symbolic"),
    ("Standard", "Hybrid", "Uses integrated graphics for everyday work and the discrete GPU for demanding apps.", None),
    ("Eco Mode", "Integrated", "Turns off the discrete GPU to reduce power use, temperature, and fan noise.", "leaf-symbolic"),
    ("Optimized", None, "Automatically adapts GPU power saving to the power source and workload.", "emblem-synchronizing-symbolic"),
)


def boot_id():
    return text("/proc/sys/kernel/random/boot_id", "")


def load_pending_gpu_request():
    try:
        with open(GPU_PENDING_PATH, encoding="utf-8") as stream:
            request = json.load(stream)
        if not isinstance(request, dict) or not isinstance(request.get("mode"), str):
            return None
        # Older versions saved only the mode. File age lets us recognize a
        # request made before this boot without pretending it is still queued.
        if not request.get("boot_id"):
            for line in text("/proc/stat", "").splitlines():
                if line.startswith("btime "):
                    request["previous_boot"] = os.path.getmtime(GPU_PENDING_PATH) < int(line.split()[1])
                    break
        return request
    except (OSError, ValueError, AttributeError):
        return None


def save_pending_gpu_mode(mode, backend):
    request = {"mode": mode, "backend": backend, "boot_id": boot_id()}
    try:
        os.makedirs(os.path.dirname(GPU_PENDING_PATH), exist_ok=True)
        temporary = GPU_PENDING_PATH + ".tmp"
        with open(temporary, "w", encoding="utf-8") as stream:
            json.dump(request, stream)
        os.replace(temporary, GPU_PENDING_PATH)
    except OSError:
        pass
    return request


def request_crossed_boot(request):
    if not request:
        return False
    current_boot = boot_id()
    return bool(request.get("previous_boot") or (
        request.get("boot_id") and current_boot and request["boot_id"] != current_boot
    ))


def clear_pending_gpu_mode():
    try:
        os.unlink(GPU_PENDING_PATH)
    except OSError:
        pass


def _parse_armoury_attributes(output):
    attributes = {}
    for name, body in re.findall(r"(?m)^([a-z_]+):\s*\n((?:[ \t].*\n?)*)", output):
        current = re.search(r"current:\s*\[\((-?\d+)\)", body)
        if current:
            attributes[name] = int(current.group(1))
        else:
            attributes[name] = None
    return attributes


def _read_supergfxctl_state():
    supported = command(["supergfxctl", "-s"])
    if supported.returncode != 0:
        return None, (supported.stderr or supported.stdout).strip() or "supergfxd is unavailable"
    labels = {
        "integrated": "Integrated", "hybrid": "Hybrid", "asusmuxdgpu": "Ultimate",
    }
    modes = []
    for token in re.findall(r"[A-Za-z][A-Za-z0-9]*", supported.stdout):
        label = labels.get(token.lower())
        if label and label not in modes:
            modes.append(label)
    if not modes:
        return None, "supergfxctl did not report any supported GPU modes"
    current_result = command(["supergfxctl", "-g"])
    current = current_result.stdout.strip() if current_result.returncode == 0 else None
    current = labels.get(current.lower(), current) if current else None
    if current not in modes:
        return None, (current_result.stderr or "supergfxctl did not report a known current mode").strip()
    pending_result = command(["supergfxctl", "-P"])
    pending = labels.get(pending_result.stdout.strip().lower()) if pending_result.returncode == 0 else None
    action_result = command(["supergfxctl", "-p"])
    action = action_result.stdout.strip() if action_result.returncode == 0 else ""
    commands = {labels[token.lower()]: token for token in re.findall(r"[A-Za-z][A-Za-z0-9]*", supported.stdout)
                if token.lower() in labels}
    return {"backend": "supergfxctl", "modes": modes, "current": current,
            "attributes": {}, "commands": commands, "pending": pending, "action": action}, None


def shutdown_gpu_worker():
    _gpu_switch_executor.shutdown(wait=False, cancel_futures=True)


class GpuPage:
    def build_gpu(self, viewport):
        content = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        device_header = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=14)
        device_header.add_css_class("gpu-device-header")
        device_icon = asus_image("ic_laptop.svg", "computer-symbolic", 42)
        if device_icon is not None:
            device_header.append(device_icon)
        device_name = pretty_product_name(text("/sys/class/dmi/id/product_name", "ASUS laptop"))
        device_title = label(device_name, "gpu-device-title")
        device_title.set_valign(Gtk.Align.CENTER)
        device_header.append(device_title)
        device_header.append(Gtk.Box(hexpand=True))
        self.gpu_current_mode = "Unavailable"
        self.gpu_current_badge = label("Checking GPU mode…", "gpu-current-badge")
        self.gpu_current_badge.set_valign(Gtk.Align.CENTER)
        device_header.append(self.gpu_current_badge)
        content.append(device_header)

        section_title = label("GPU Mode", "gpu-section-title")
        content.append(section_title)

        self.gpu_mode_grid = Gtk.Grid()
        self.gpu_mode_grid.add_css_class("gpu-mode-grid")
        self.gpu_mode_grid.set_column_homogeneous(True)
        self.gpu_mode_grid.set_column_spacing(12)
        self.gpu_mode_grid.set_row_spacing(12)
        self.gpu_cards = {}
        self.gpu_card_status = {}
        for index, (title, mode, description, badge_icon) in enumerate(GPU_MODE_CARDS):
            button, status = self._build_gpu_mode_card(title, description, badge_icon)
            button.connect("clicked", self.on_request_gpu, title)
            self.gpu_mode_grid.attach(button, index % 2, index // 2, 1, 1)
            self.gpu_cards[title] = button
            self.gpu_card_status[title] = status
        content.append(self.gpu_mode_grid)
        self._gpu_columns = 2
        adjustment = viewport.get_hadjustment()
        adjustment.connect("notify::page-size", self._resize_gpu_modes)
        self._resize_gpu_modes(adjustment)

        self.gpu_mode_feedback = label("Checking available GPU controls…", "gpu-mode-feedback")
        self.gpu_mode_feedback.set_wrap(True)
        self.gpu_mode_feedback.set_margin_top(6)
        content.append(self.gpu_mode_feedback)

        self.gpu_pending_request = load_pending_gpu_request()
        self.gpu_pending_mode = (self.gpu_pending_request or {}).get("mode")
        self.gpu_backend = None
        self.gpu_supported_modes = []
        self.gpu_mode_commands = {}
        self.gpu_state_refresh_in_progress = False
        self.refresh_gpu_state()
        return content

    def _resize_gpu_modes(self, adjustment, *_):
        columns = 4 if adjustment.get_page_size() >= 920 else 2
        if columns == self._gpu_columns:
            return
        layout = self.gpu_mode_grid.get_layout_manager()
        for index, button in enumerate(self.gpu_cards.values()):
            cell = layout.get_layout_child(button)
            cell.set_property("column", index % columns)
            cell.set_property("row", index // columns)
        self._gpu_columns = columns

    @staticmethod
    def draw_gpu_symbol(area, cr, width, height, title):
        """Draw scalable chip, dual-fan, single-fan and automatic mode symbols."""
        color = area.get_style_context().get_color()
        cr.save()
        cr.translate(width / 2, height / 2)
        unit = min(width / 130, height / 88)
        cr.scale(unit, unit)
        cr.set_source_rgb(color.red, color.green, color.blue)
        cr.set_line_width(2)
        if title == "Eco Mode":
            for n in range(4):
                for x in range(-21, 22, 7):
                    cr.move_to(x, -32)
                    cr.line_to(x, -26)
                cr.rotate(math.pi / 2)
            cr.rectangle(-26, -26, 52, 52)
            cr.rectangle(-18, -18, 36, 36)
            cr.stroke()
            cr.move_to(-10, 10)
            cr.curve_to(-16, -10, 2, -5, 11, -12)
            cr.curve_to(13, 6, 5, 12, -10, 10)
            cr.line_to(4, -3)
            cr.stroke()
        else:
            cr.rectangle(-50, -23, 100, 46)
            cr.move_to(-56, -30)
            cr.line_to(-56, 30)
            cr.move_to(-35, 28)
            cr.line_to(15, 28)
            cr.stroke()
            for x in (-25, 25):
                cr.save()
                cr.translate(x, 0)
                cr.arc(0, 0, 17, 0, math.tau)
                cr.stroke()
                if x > 0 and title == "Ultimate":
                    for px, py in ((3,-13), (-9,2), (-1,2), (-4,13), (9,-2), (1,-2)):
                        cr.line_to(px, py)
                    cr.fill()
                elif x > 0 and title == "Optimized":
                    for _ in range(2):
                        cr.arc(0, 0, 10, .15, 2.8)
                        cr.rel_line_to(6, 1)
                        cr.stroke()
                        cr.rotate(math.pi)
                else:
                    for _ in range(7):
                        cr.move_to(3, 0)
                        cr.curve_to(13, -3, 14, 2, 12, 6)
                        cr.line_to(3, 1)
                        cr.fill()
                        cr.rotate(math.tau / 7)
                cr.restore()
        cr.restore()

    def _build_gpu_mode_card(self, title, description, badge_icon):
        button = Gtk.Button()
        button.add_css_class("gpu-mode-card")
        body = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        body.set_valign(Gtk.Align.CENTER)
        body.set_halign(Gtk.Align.FILL)

        artwork = Gtk.DrawingArea()
        artwork.set_content_width(130)
        artwork.set_content_height(88)
        artwork.add_css_class("gpu-symbol")
        artwork.set_draw_func(self.draw_gpu_symbol, title)
        body.append(artwork)

        title_label = label(title, "gpu-mode-title")
        title_label.set_xalign(.5)
        title_label.set_justify(Gtk.Justification.CENTER)
        body.append(title_label)
        description_label = label(description, "gpu-mode-description")
        description_label.set_xalign(.5)
        description_label.set_justify(Gtk.Justification.CENTER)
        description_label.set_valign(Gtk.Align.START)
        body.append(description_label)
        status = label("Checking support…", "gpu-mode-status")
        status.set_xalign(.5)
        status.set_justify(Gtk.Justification.CENTER)
        body.append(status)
        button.set_child(body)
        return button, status

    def _read_gpu_state(self):
        # The running service owns driver unloading and PCI removal. Firmware
        # flags can remain unchanged after a successful service-managed switch.
        state, error = _read_supergfxctl_state()
        if state:
            return state, None
        result = command(["asusctl", "armoury", "list"])
        attributes = {}
        if result.returncode == 0:
            attributes = _parse_armoury_attributes(result.stdout)
            if "dgpu_disable" in attributes and attributes["dgpu_disable"] in (0, 1):
                mux_available = "gpu_mux_mode" in attributes and attributes["gpu_mux_mode"] in (0, 1)
                modes = ["Integrated", "Hybrid"]
                if mux_available:
                    modes.append("Ultimate")
                dgpu_disabled = attributes["dgpu_disable"] == 1
                mux_mode = attributes.get("gpu_mux_mode")
                if dgpu_disabled:
                    current = "Integrated"
                elif mux_available and mux_mode == 0:
                    current = "Ultimate"
                else:
                    current = "Hybrid"
                return {
                    "backend": "armoury", "modes": modes, "current": current,
                    "attributes": attributes,
                }, None

        armoury_error = (result.stderr or result.stdout).strip()
        if "dgpu_disable" not in attributes:
            detail = armoury_error or "ASUS dGPU firmware control is not available"
            return None, f"{detail}. {error}"
        return None, error

    def refresh_gpu_state(self):
        """Probe GPU services off the GTK thread, then apply state on GTK."""
        # Keep the helper directly usable by headless tests and small tools
        # that instantiate the page without building its GTK widgets.
        if not hasattr(self, "gpu_state_refresh_in_progress"):
            self._apply_gpu_state(*self._read_gpu_state())
            return
        if self.gpu_state_refresh_in_progress:
            return
        self.gpu_state_refresh_in_progress = True
        future = _gpu_switch_executor.submit(self._read_gpu_state)
        future.add_done_callback(
            lambda completed: GLib.idle_add(self._finish_gpu_state_refresh, completed)
        )

    def _finish_gpu_state_refresh(self, future):
        if getattr(self, "closed_for_updates", False):
            return GLib.SOURCE_REMOVE
        try:
            state, error = future.result()
        except Exception as exc:
            state, error = None, str(exc)
        self.gpu_state_refresh_in_progress = False
        self._apply_gpu_state(state, error)
        return GLib.SOURCE_REMOVE

    def _apply_gpu_state(self, state, error):
        if state is None:
            self.gpu_backend = None
            self.gpu_supported_modes = []
            self.gpu_current_mode = "Unavailable"
            self.gpu_current_badge.set_text("GPU MODE UNAVAILABLE")
            for title, button in self.gpu_cards.items():
                button.set_sensitive(False)
                button.remove_css_class("active")
                button.remove_css_class("pending")
                self.gpu_card_status[title].set_text("Unavailable")
            self.gpu_mode_feedback.set_text(error or "No GPU switching control is available.")
            if hasattr(self, "dashboard_gpu_mode_value"):
                self.dashboard_gpu_mode_value.set_text("Unavailable")
            return

        self.gpu_backend = state["backend"]
        self.gpu_supported_modes = state["modes"]
        self.gpu_mode_commands = state.get("commands", {})
        self.gpu_current_mode = state["current"] or "Unavailable"

        if self.gpu_pending_mode == state["current"] and not state.get("pending"):
            self.gpu_pending_mode = None
            self.gpu_pending_request = None
            clear_pending_gpu_mode()
        failed_mode = None
        if (self.gpu_pending_mode and state["current"] and
                request_crossed_boot(self.gpu_pending_request) and not state.get("pending")):
            failed_mode = self.gpu_pending_mode
        pending_mode = state.get("pending") or (None if failed_mode else self.gpu_pending_mode)
        current_card = self._card_title_for_mode(state["current"])
        pending_card = self._card_title_for_mode(pending_mode) if pending_mode else None
        if pending_mode in state["modes"]:
            if state["backend"] == "armoury":
                feedback = f"{pending_card} is pending. Reboot to apply the firmware change."
                shown_dashboard_mode = f"{pending_card} · pending reboot"
            else:
                action = state.get("action") or "Check the GPU service for the required action."
                feedback = f"{pending_card} is pending. {action}"
                shown_dashboard_mode = f"{pending_card} · pending"
        elif failed_mode:
            feedback = (f"The computer restarted, but {self._card_title_for_mode(failed_mode)} did not take effect. "
                        f"Current mode: {current_card}. Select the desired mode to try again.")
            shown_dashboard_mode = current_card or "Unavailable"
        else:
            feedback = "Changes are applied by ASUS firmware during shutdown and take effect after reboot." \
                if state["backend"] == "armoury" else "Mode availability and changes are managed by supergfxd."
            shown_dashboard_mode = current_card or "Unavailable"
        self.gpu_current_badge.set_text(f"CURRENT · {current_card or 'Unavailable'}")
        mode_by_card = {title: mode for title, mode, _description, _icon in GPU_MODE_CARDS}
        for title, button in self.gpu_cards.items():
            mode = mode_by_card[title]
            supported = mode is not None and mode in state["modes"]
            active = supported and mode == state["current"]
            pending = supported and title == pending_card
            button.set_sensitive(supported)
            for css_class in ("active", "pending"):
                button.remove_css_class(css_class)
            if pending:
                button.add_css_class("pending")
                self.gpu_card_status[title].set_text("PENDING REBOOT" if state["backend"] == "armoury" else "CHANGE PENDING")
            elif active:
                button.add_css_class("active")
                self.gpu_card_status[title].set_text("ACTIVE MODE")
            elif mode and mode == failed_mode:
                self.gpu_card_status[title].set_text("CHANGE NOT APPLIED")
            elif not supported:
                reason = "Requires a GPU MUX" if title == "Ultimate" else (
                    "Automatic switching unavailable" if title == "Optimized" else "Unavailable"
                )
                self.gpu_card_status[title].set_text(reason.upper())
            else:
                self.gpu_card_status[title].set_text("SELECT MODE")
        if current_card and not pending_card and not failed_mode:
            feedback = f"Current GPU mode: {current_card}. {feedback}"
        self.gpu_mode_feedback.set_text(feedback)
        if hasattr(self, "dashboard_gpu_mode_value"):
            self.dashboard_gpu_mode_value.set_text(shown_dashboard_mode)

    def on_request_gpu(self, _button, card_title):
        if getattr(self, "gpu_switch_in_progress", False) or getattr(self, "gpu_action_dialog", None) is not None:
            return
        mode = next((mode for title, mode, _description, _icon in GPU_MODE_CARDS if title == card_title), None)
        if mode is None or mode not in self.gpu_supported_modes:
            return
        current = self.gpu_current_mode
        if mode == current and self.gpu_pending_mode is None:
            self.toast(f"{card_title} is already active")
            return
        self._start_gpu_switch(mode, card_title)

    @staticmethod
    def _card_title_for_mode(mode):
        return next((title for title, value, _description, _icon in GPU_MODE_CARDS if value == mode), mode)

    def _start_gpu_switch(self, mode, card_title):
        self.gpu_switch_in_progress = True
        self.gpu_mode_feedback.set_text(f"Applying {card_title}… The app will remain responsive.")
        for button in self.gpu_cards.values():
            button.set_sensitive(False)
        backend = self.gpu_backend
        command_name = self.gpu_mode_commands.get(mode, mode)
        future = _gpu_switch_executor.submit(
            self._set_armoury_gpu_mode if backend == "armoury" else command,
            mode if backend == "armoury" else ["supergfxctl", "-m", command_name],
        )
        future.add_done_callback(
            lambda completed: GLib.idle_add(self._finish_gpu_switch, completed, mode, card_title)
        )

    def _finish_gpu_switch(self, future, mode, card_title):
        if getattr(self, "closed_for_updates", False):
            return GLib.SOURCE_REMOVE
        self.gpu_switch_in_progress = False
        try:
            result = future.result()
        except Exception as error:
            result = subprocess.CompletedProcess([], 1, "", str(error))
        if result.returncode == 0:
            self.gpu_pending_mode = mode
            self.gpu_pending_request = save_pending_gpu_mode(mode, self.gpu_backend)
            pending_text = (
                f"{card_title} is pending. Reboot to apply the firmware change."
                if self.gpu_backend == "armoury"
                else f"{card_title} is pending. Follow the logout or reboot action required by supergfxd."
            )
            self.gpu_mode_feedback.set_text(pending_text)
            if hasattr(self, "dashboard_gpu_mode_value"):
                self.dashboard_gpu_mode_value.set_text(
                    f"{card_title} · pending reboot" if self.gpu_backend == "armoury" else f"{card_title} · pending"
                )
            self.toast(f"{card_title} change requested")
            self._show_gpu_restart_prompt(card_title, result.stdout)
            self.refresh_gpu_state()
        else:
            detail = (result.stderr or result.stdout).strip() or "GPU mode command failed"
            self.gpu_mode_feedback.set_text(detail)
            self.toast("GPU mode change failed: " + detail)
            self.refresh_gpu_state()
        return GLib.SOURCE_REMOVE

    def _show_gpu_restart_prompt(self, card_title, action=""):
        """Offer the session action required by the selected backend."""
        if getattr(self, "gpu_action_dialog", None) is not None:
            return
        action = action.lower()
        if self.gpu_backend == "armoury" or "reboot" in action or "restart" in action:
            response, title, button = "restart", "Restart to apply GPU mode?", "Restart now"
            instruction = "restart"
        elif "logout" in action or "log out" in action:
            response, title, button = "logout", "Log out to apply GPU mode?", "Log out now"
            instruction = "log out"
        else:
            return
        self.gpu_mode_feedback.set_text(f"{card_title} is pending. Save your work and {instruction} to apply it.")
        dialog = Adw.AlertDialog(
            heading=title,
            body=f"Save your work before you {instruction} to activate {card_title}. You can also choose Later and {instruction} when ready.",
        )
        dialog.add_response("later", "Later")
        dialog.add_response(response, button)
        dialog.set_response_appearance(response, Adw.ResponseAppearance.SUGGESTED)
        dialog.set_default_response("later")
        dialog.set_close_response("later")
        dialog.connect("response", self.on_gpu_action_response)
        self.gpu_action_dialog = dialog
        dialog.present(self)

    def on_gpu_action_response(self, dialog, response):
        if self.gpu_action_dialog is dialog:
            self.gpu_action_dialog = None
        if response not in ("restart", "logout"):
            return
        self.gpu_mode_feedback.set_text("Logging out to apply the GPU mode…" if response == "logout" else "Restarting to apply the GPU mode…")
        # Keep the GTK loop free while logind authorizes and schedules reboot.
        args = ["gnome-session-quit", "--logout", "--no-prompt"] if response == "logout" else ["systemctl", "reboot"]
        future = _gpu_switch_executor.submit(command, args)
        future.add_done_callback(lambda completed: GLib.idle_add(self._finish_gpu_session_action, completed))

    def _finish_gpu_session_action(self, future):
        if getattr(self, "closed_for_updates", False):
            return GLib.SOURCE_REMOVE
        try:
            result = future.result()
            if result.returncode != 0:
                self.gpu_mode_feedback.set_text((result.stderr or result.stdout).strip() or "Session action failed. Log out or restart from the desktop menu.")
        except Exception as error:
            self.gpu_mode_feedback.set_text(f"Session action failed: {error}")
        return GLib.SOURCE_REMOVE

    def _set_armoury_gpu_mode(self, mode):
        state, error = self._read_gpu_state()
        if state is None or state["backend"] != "armoury":
            return subprocess.CompletedProcess([], 1, "", error or "ASUS firmware GPU controls are unavailable")
        attributes = state["attributes"]
        if mode == "Integrated":
            requested = [("dgpu_disable", 1)]
            if "gpu_mux_mode" in attributes:
                requested.append(("gpu_mux_mode", 1))
        elif mode == "Hybrid":
            requested = [("dgpu_disable", 0)]
            if "gpu_mux_mode" in attributes:
                requested.append(("gpu_mux_mode", 1))
        elif mode == "Ultimate" and "gpu_mux_mode" in attributes:
            requested = [("dgpu_disable", 0), ("gpu_mux_mode", 0)]
        else:
            return subprocess.CompletedProcess([], 2, "", f"Unsupported GPU mode: {mode}")

        for property_name, value in requested:
            result = command(["asusctl", "armoury", "set", property_name, str(value)])
            if result.returncode != 0:
                return result
        return subprocess.CompletedProcess([], 0, f"{mode} queued", "")
