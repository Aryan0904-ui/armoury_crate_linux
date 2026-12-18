"""Application-wide GTK styling."""
from pathlib import Path
from typography import FONT_FAMILY, FONT_SIZES

CSS = b"""
* { font-family: __FONT_FAMILY__, sans-serif; }
window { background: #000000; color: #f4f5f8; }
window .main-content { background: #000000; }
window .sidebar { background: #050505; border-right: 1px solid #232833; padding: 14px 9px; }
window .brand { padding: 8px 4px 16px; }
window .brand-mark { color: #ff334f; font-size: 26px; font-weight: 900; }
window .brand-title { color: #f4f5f8; font-size: 12px; font-weight: 800; letter-spacing: 0.4px; }
window button.nav { min-height: 46px; border-radius: 3px; margin: 2px 0; color: #9da4b2; background: transparent; border: 1px solid transparent; box-shadow: none; font-size: 15px; }
window button.nav:checked { background: rgba(229, 43, 69, 0.14); border-color: rgba(255, 64, 89, 0.55); color: #fff; box-shadow: none; }
window button.nav:hover { background: #191d25; color: #fff; }
window .nav-section { color: #68707d; font-size: 9px; font-weight: 800; letter-spacing: 1.6px; padding: 12px 10px 3px; }
window .page-title { font-size: 28px; font-weight: 800; color: #f8f8fa; }
window .eyebrow { font-size: 10px; font-weight: 800; letter-spacing: 2px; color: #ff5268; }
window .subtle { color: #9097a5; }
window .diagnostic-panel { margin-top: 10px; background: #111419; border: 1px solid #2b303a; border-radius: 10px; padding: 4px 18px; }
window .diagnostic-row { min-height: 62px; padding: 10px 2px; border-bottom: 1px solid #252a33; }
window .diagnostic-row:last-child { border-bottom: 0; }
window .diagnostic-title { color: #e8eaf0; font-size: 13px; font-weight: 750; }
window .diagnostic-detail { color: #7f8795; font-size: 10px; }
window .diagnostic-value { color: #74d6a0; font-size: 12px; font-weight: 800; }
window button.secondary-button { min-height: 38px; padding: 8px 15px; color: #d5dae3; background: #1b2029; border: 1px solid #353c48; border-radius: 7px; box-shadow: none; }
window button.secondary-button:hover { background: #252b36; border-color: #566171; box-shadow: none; }
window .surface.hero { background: #101114; border: 0; border-radius: 0; padding: 22px; }
window .hero-title { font-size: 23px; font-weight: 800; }
window .hero-device { font-size: 27px; font-weight: 900; }
window .hero-tag { color: #9aa2b1; font-size: 10px; font-weight: 800; letter-spacing: 2px; }
window .hero-spec { color: #c3c9d4; font-size: 12px; }
window .hero-value { font-size: 13px; font-weight: 900; color: #ff465d; letter-spacing: 2px; }
window .surface { background: #151820; border: 1px solid #292e39; border-radius: 12px; padding: 17px; }
window .surface-title { color: #858d9c; font-size: 10px; font-weight: 800; letter-spacing: 1.5px; }
window .surface-value { color: #f4f5f8; font-size: 21px; font-weight: 750; }
window button.quick-link { background: #151820; border: 1px solid #292e39; border-radius: 9px; color: #e9ebef; padding: 11px 14px; box-shadow: none; }
window button.quick-link:hover { background: #1b1e27; border-color: #555d6b; color: #fff; box-shadow: none; }
window .profile-symbol { font-size: 20px; color: #ff465d; font-weight: 900; }
window button.accent-button { background-color: #e52b45; background-image: none; color: #ffffff; font-weight: 800; border: 0; border-radius: 8px; padding: 9px 18px; box-shadow: none; }
window button.accent-button:hover { background-color: #fa3c56; background-image: none; box-shadow: none; }
window scale.ac-slider trough highlight { background-color: #e52b45; background-image: none; }
window scale.ac-slider trough highlight:disabled { background-color: #4a4f5a; background-image: none; }
window scale.ac-slider slider { background-color: #f4f5f8; background-image: none; border: 2px solid #e52b45; }
window .status-dot { color: #66dc9a; font-size: 13px; }
window .status-dot.off { color: #c9584f; font-size: 13px; }
window .footer { color: #69717f; font-size: 10px; }
window separator { background: #262b35; }
window .info-icon { opacity: 0.92; }
window .info-key { color: #7d8492; font-size: 10px; font-weight: 800; letter-spacing: 1.5px; }
window .info-val { color: #f4f5f8; font-size: 13px; font-weight: 700; }
window .opt-key { color: #9aa2b1; font-size: 10px; font-weight: 800; letter-spacing: 1.5px; }
window .swatch { border-radius: 8px; border: 1px solid #303641; }
window .lighting-description { color: #9299a7; font-size: 12px; }
window .lighting-layout { min-width: 520px; }
window .lighting-section-header { min-height: 42px; margin-bottom: 2px; }
window .lighting-section-icon { min-width: 36px; min-height: 36px; padding: 7px; color: #ff5369; background: rgba(229,43,69,.10); border-radius: 4px; }
window .lighting-section-title { color: #f3f4f7; font-size: 15px; font-weight: 750; }
window .lighting-section-description { color: #8f98a7; font-size: 11px; }
window grid.lighting-effects-grid { margin-top: 4px; }
window button.lighting-effect-button { min-width: 58px; min-height: 66px; padding: 8px 5px; color: #b9bdc5; background: #15171b; border: 1px solid #30343a; border-radius: 3px; box-shadow: none; }
window button.lighting-effect-button:hover { color: #fff; background: rgba(255,255,255,.045); border-color: #353840; box-shadow: none; }
window button.lighting-effect-button:checked { color: #fff; background: rgba(229,43,69,.10); border-color: rgba(229,43,69,.65); box-shadow: inset 0 -2px #f32942; }
window .lighting-effect-icon { color: #aeb2bb; }
window button.lighting-effect-button:checked .lighting-effect-icon { color: #ff334f; }
window .lighting-effect-label { min-height: 26px; color: inherit; font-size: 10px; font-weight: 650; }
window .lighting-settings-heading { color: #e2e4e9; font-size: 11px; font-weight: 800; letter-spacing: 1.2px; }
window .lighting-selected-effect { color: #f4f5f8; font-size: 16px; font-weight: 750; }
window .lighting-description { color: #9299a7; font-size: 11px; }
window .lighting-control-heading { color: #b8bdc6; font-size: 10px; font-weight: 750; letter-spacing: .8px; }
window .lighting-brightness-value { color: #c5cad3; font-size: 11px; font-weight: 650; }
window .lighting-status { min-height: 14px; color: #8791a0; font-size: 10px; }
window .lighting-color-row { min-height: 40px; padding: 3px 0; }
window .lighting-color-label { min-width: 66px; color: #9da5b2; font-size: 9px; font-weight: 700; letter-spacing: .7px; }
window button.lighting-color-swatch { min-width: 29px; min-height: 29px; padding: 3px; border-radius: 999px; background: transparent; border: 1px solid transparent; box-shadow: none; }
window button.lighting-color-swatch:hover { background: #252a34; border-color: #5b6371; box-shadow: none; }
window button.lighting-color-swatch.selected { background: rgba(229,43,69,.14); border-color: #ff4059; box-shadow: none; }
window .lighting-color-picker-overlay { min-width: 38px; min-height: 38px; }
window button.color-picker-button { min-width: 36px; min-height: 36px; padding: 0; border-radius: 999px; }
window .lighting-color-picker-pin { padding: 3px; color: #fff; background: rgba(16,17,20,.9); border: 1px solid rgba(255,255,255,.7); border-radius: 999px; }
window scale.lighting-slider { min-height: 25px; }
window scale.lighting-slider trough { min-height: 4px; background: #373a40; border-radius: 0; }
window scale.lighting-slider trough highlight { background: #f32942; border-radius: 0; }
window scale.lighting-slider slider { min-width: 13px; min-height: 13px; background: #e5e7eb; border: 1px solid #ff334f; border-radius: 2px; }
window box.lighting-settings > separator { background: #36383d; }
window button.lighting-direction-button { min-width: 38px; min-height: 32px; color: #aeb5c0; background: #17191e; border: 1px solid #34373d; border-radius: 3px; box-shadow: none; }
window button.lighting-direction-button:checked { color: #fff; background: rgba(229,43,69,.2); border-color: #ef334c; }
window .color-palette { margin-top: 2px; margin-bottom: 8px; }
window button.color-swatch { min-width: 34px; min-height: 34px; padding: 3px; border-radius: 999px; background: transparent; border: 1px solid transparent; box-shadow: none; }
window button.color-swatch:hover { background: #252a34; border-color: #5b6371; box-shadow: none; }
window button.color-swatch.selected { background: rgba(229, 43, 69, 0.14); border-color: #ff4059; box-shadow: none; }
window .color-chip { min-width: 22px; min-height: 22px; }
window .color-picker-button { min-height: 36px; }
window headerbar { background: #050505; border-bottom: 1px solid #232833; box-shadow: none; }
window headerbar button { box-shadow: none; }
window .header-title { color: #f4f5f8; font-size: 15px; font-weight: 600; letter-spacing: 0; }
window .monitor-value { font-size: 15px; font-weight: 800; }
window .surface.monitor-card { padding: 20px 4px; background: transparent; border: 0; border-radius: 0; }
window .monitor-panel-title { color: #f4f5f8; font-size: 22px; font-weight: 600; letter-spacing: 0.3px; }
window .monitor-header { color: #f4f5f8; font-size: 17px; font-weight: 700; }
window .device-hero { min-height: 205px; padding: 22px; border: 1px solid #303641; border-radius: 12px; background: #0b0e13; }
window .device-hero-copy { background: linear-gradient(90deg, rgba(9, 11, 16, .97), rgba(9, 11, 16, .82) 56%, rgba(9, 11, 16, .08)); padding: 18px; }
window .resource-toolbar-sep { margin: 4px 2px; background: #3a4252; }
window .resource-toolbar-item { min-height: 34px; }
window .resource-toolbar-dropdown { min-height: 34px; min-width: 96px; }
window .resource-recording { color: #ff5268; font-size: 11px; font-weight: 800; letter-spacing: 1.2px; }
window .resource-paused { color: #7d8899; font-size: 11px; font-weight: 800; letter-spacing: 1.2px; }
window .resource-status-pill { min-height: 34px; min-width: 120px; padding: 4px 14px; background: rgba(255,82,104,.06); border: 1px solid rgba(255,82,104,.18); border-radius: 6px; }
window .resource-toolbar-label { color: #7d8a9d; font-size: 9px; font-weight: 800; letter-spacing: 1.4px; }
window .resource-metrics-heading { color: #98a4b6; font-size: 10px; font-weight: 800; letter-spacing: 1.6px; }
window .device-resource-detail { color: #6e7a8c; font-size: 11px; }
window .resource-metric-row { min-height: 32px; padding: 4px 6px; border-bottom: 1px solid rgba(120, 130, 150, .08); border-radius: 4px; }
window .resource-metric-row:hover { background: rgba(80, 130, 220, .06); }
window .resource-metric-dot { min-width: 14px; font-size: 10px; }
window .resource-metric-name { color: #c0c9d6; font-size: 11px; font-weight: 500; }
window .resource-metric-value { min-width: 68px; color: #f0f3f8; font-size: 11px; font-weight: 700; font-variant-numeric: tabular-nums; }
window .device-details-overview > image { color: #ff5268; }
window .device-details-overview-title { color: #f3f5f8; font-size: 18px; font-weight: 800; }
window .device-details-overview-copy { color: #8993a3; font-size: 11px; }
window .device-details-overview-label { color: #7d8798; font-size: 9px; font-weight: 800; letter-spacing: 1.2px; }
window .device-details-overview-status { color: #6bd49c; font-size: 11px; font-weight: 800; letter-spacing: 1px; }
window .device-details-cpu { }
window .device-details-memory { }
window .device-details-gpu { margin-top: 0; }
window .device-details-storage { }
window .device-details-heading { min-height: 30px; margin-bottom: 12px; padding-bottom: 9px; border-bottom: 1px solid #2a303b; }
window .device-details-icon { color: #e52b45; }
window .device-detail-name { min-width: 92px; color: #8b95a5; font-size: 11px; }
window .device-detail-value { color: #f0f2f6; font-size: 11px; font-weight: 650; font-variant-numeric: tabular-nums; }
window .device-storage-row { padding: 12px 0 2px; border-top: 1px solid rgba(120,130,150,.16); }
window .applications-heading { min-height: 42px; margin-bottom: 12px; }
window .applications-list-headings { min-height: 38px; padding: 0 14px; border-bottom: 1px solid #353e4d; }
window .device-process-column { color: #7d8a9d; font-size: 9px; font-weight: 800; letter-spacing: 1px; }
window .application-row { min-height: 46px; padding: 4px 14px; border-bottom: 1px solid rgba(120, 130, 150, .08); border-radius: 4px; transition: background 150ms ease; }
window .application-row:hover { background: rgba(80, 145, 230, .08); }
window .applications-row-alt { background: rgba(255,255,255,.015); }
window .device-process-name { color: #e5e8ed; font-size: 12px; font-weight: 500; }
window .application-icon { min-width: 24px; color: #9aabbc; }
window .device-process-value { color: #d4d9e1; font-size: 11px; font-weight: 600; font-variant-numeric: tabular-nums; }
window .dashboard-top { margin-bottom: 16px; }
window .dashboard-monitor { min-width: 400px; }
window .dashboard-monitor-grid { min-width: 400px; }
window .dashboard-metric { padding: 12px; border-radius: 9px; }
window .dashboard-metric .monitor-value { font-size: 14px; }
window .system-info-panel { padding: 16px 18px; }
window .system-info-row { min-height: 27px; }
window .system-info-row:not(:last-child) { border-bottom: 1px solid rgba(120, 128, 142, .12); }
window .system-info-row .info-key { min-width: 150px; }
window .sidebar-brand { padding: 8px 5px 16px; }
window .sidebar-brand-name { font-size: 11px; font-weight: 800; letter-spacing: .7px; }
window .sidebar-brand-subtitle { color: #737b88; font-size: 9px; letter-spacing: 1.6px; }
window .sidebar { padding: 8px 4px; }
window .sidebar-brand { padding: 4px 2px 10px; }
window .sidebar-menu-button { min-width: 34px; min-height: 34px; padding: 4px; background: transparent; border: 0; box-shadow: none; }
window button.nav { min-height: 40px; margin: 1px 0; padding: 4px 3px; font-size: 13px; }
window button.nav:checked { background: linear-gradient(90deg, rgba(229,43,69,.24), rgba(229,43,69,.06)); border-color: transparent; border-left: 3px solid #e52b45; }
window .ac-dashboard { padding: 8px 10px 12px; }
window .dashboard-toolbar { min-height: 48px; }
window .dashboard-brand-image { min-width: 105px; min-height: 32px; }
window .dashboard-system-strip { min-height: 100px; padding: 12px 10px; background: linear-gradient(100deg, #050505, #000000); border: 1px solid #303741; border-radius: 4px; }
window .dashboard-system-heading { min-height: 30px; color: #f1f3f6; font-size: __FONT_SIZE_DASHBOARD_HEADING__px; font-weight: 700; }
window .dashboard-system-info-item { padding: 0 13px; }
window .dashboard-info-icon { color: #a7b2c3; }
window .dashboard-info-label { color: #929cab; font-size: __FONT_SIZE_DASHBOARD_CAPTION__px; font-weight: 800; letter-spacing: 1.5px; }
window .dashboard-info-value { color: #f1f3f6; font-size: __FONT_SIZE_DASHBOARD_INFO__px; font-weight: 650; }
window .dashboard-system-strip separator { margin: 2px 0; background: #303741; }
window .dashboard-module { background: repeating-linear-gradient(135deg, #000000, #000000 3px, #070707 3px, #070707 5px); border: 1px solid #394047; border-radius: 3px; padding: 10px; }
window .dashboard-module.dashboard-cpu-panel { border: 0; }
window .dashboard-module-title { min-height: 30px; padding: 4px 8px; color: #dce1e8; font-size: __FONT_SIZE_DASHBOARD_HEADING__px; font-weight: 700; background: repeating-linear-gradient(135deg, #030303, #030303 4px, #0a0a0a 4px, #0a0a0a 6px); border: 1px solid #48515a; }
window .dashboard-compact-module { padding: 7px 9px; }
window .dashboard-stat-row { min-height: 24px; }
window .dashboard-stat-name { color: #d7dce4; font-size: __FONT_SIZE_DASHBOARD_BODY__px; }
window .dashboard-stat-value { color: #fff; font-size: __FONT_SIZE_DASHBOARD_STAT__px; font-weight: 700; }
window .dashboard-resource-card { min-width: 0; padding: 2px 3px; }
window .dashboard-resource-row { min-width: 0; }
window .dashboard-resource-meter { min-width: 72px; min-height: 72px; }
window .dashboard-resource-card .dashboard-value-large { font-size: __FONT_SIZE_DASHBOARD_READING__px; }
window .dashboard-compact-module .dashboard-stat-row { min-height: 23px; }
window .dashboard-stat-meter { min-height: 9px; margin: 0 0 3px 0; }
window .dashboard-tiny { color: #8b949e; font-size: __FONT_SIZE_DASHBOARD_CAPTION__px; }
window .dashboard-quick-button { background: linear-gradient(#282b30, #101216); color: #f2f4f6; border: 1px solid #5b6065; border-radius: 2px; padding: 6px 10px; box-shadow: none; }
window .dashboard-mode-button { background: transparent; color: #ddd; border: 0; border-bottom: 2px solid #40464e; border-radius: 0; padding: 8px 4px; box-shadow: none; }
window .dashboard-mode-button.active { color: #ff5268; border-bottom-color: #ff334f; background: rgba(229,43,69,.1); }
window .dashboard-cpu-gauge { min-height: 260px; }
window .dashboard-gauge-value { font-size: __FONT_SIZE_DASHBOARD_TEMPERATURE__px; font-weight: 700; color: #f5f6f8; }
window .dashboard-gauge-label { color: #b7bdc7; font-size: __FONT_SIZE_DASHBOARD_SECONDARY__px; }
window .dashboard-profile-entry { min-height: 68px; margin: 4px; padding: 12px 14px; }
window .dashboard-profile-entry .profile-symbol { min-width: 28px; margin-right: 4px; padding: 0; background: transparent; border: 0; border-radius: 0; color: #ff5268; font-size: 20px; }
window .dashboard-profile-entry.active { background: rgba(229,43,69,.12); border-bottom: 2px solid #e52b45; }
window .dashboard-profile-row { margin-top: 8px; }
window button.dashboard-profile-name { min-height: 34px; padding: 5px 8px; color: #dce1e8; background: transparent; border: 0; border-bottom: 2px solid #3a4049; border-radius: 0; box-shadow: none; font-size: __FONT_SIZE_DASHBOARD_BODY__px; }
window button.dashboard-profile-name:hover { color: #fff; background: rgba(255,255,255,.05); }
window button.dashboard-profile-name.active { color: #ff5268; background: rgba(229,43,69,.10); border-bottom-color: #ff334f; }
window button.dashboard-action-button { min-height: 42px; padding: 7px 10px; background: #151a22; border: 1px solid #303742; border-radius: 4px; color: #e9edf3; box-shadow: none; }
window button.dashboard-action-button:hover { background: #202630; border-color: #596474; box-shadow: none; }
window .dashboard-action-label { color: #e9edf3; font-size: __FONT_SIZE_DASHBOARD_BODY__px; font-weight: 650; }
window .dashboard-battery-icon { min-height: 38px; }
window .dashboard-unsupported { color: #7d858f; font-size: __FONT_SIZE_DASHBOARD_SECONDARY__px; }
window .dashboard-value-large { font-size: __FONT_SIZE_DASHBOARD_READING__px; font-weight: 700; color: #f7f8fa; }
window button.mode-option { background: transparent; border: 0; border-bottom: 1px solid #34363b; border-radius: 0; padding: 12px 10px 16px; box-shadow: none; }
window button.mode-option:hover { background: #141417; box-shadow: none; }
window button.mode-option.active { background: linear-gradient(180deg, transparent, rgba(220, 26, 47, .13)); border-bottom: 3px solid #e52b45; }
window levelbar.ac-level trough { background: #232833; border: none; border-radius: 2px; padding: 0; }
window levelbar.ac-level block { min-height: 4px; border: none; border-radius: 2px; padding: 0; }
window levelbar.ac-level block.filled { background: linear-gradient(90deg, #8a63ff, #ff4059); }

/* Secondary pages share the dashboard's textured headers and graphite surfaces. */
window .section-body { padding: 16px 22px 28px; background: #08090c; }
window .section-header {
    min-height: 100px; padding: 18px 24px;
    background-color: #09090c;
    background-image: linear-gradient(90deg, #101116 0%, rgba(13,14,19,.95) 32%, rgba(12,13,18,.05) 85%), url("__CHASSIS__");
    background-repeat: no-repeat;
    background-size: cover;
    background-position: center;
    border: 1px solid #303139; border-left: 3px solid #ff254c;
}
window .section-header image, window .control-row image { color: #ff536a; }
window .section-name { color: #ffffff; font-size: 27px; font-weight: 800; letter-spacing: -.4px; }
window .section-header .section-copy { color: #d3d6de; text-shadow: 0 1px 3px #000; }
window .section-copy, window .gpu-mode-description, window .battery-mode-description,
window .lighting-description { color: #adb4c0; font-size: 12px; }
window .section-body button:focus-visible { outline: 2px solid #ff8696; outline-offset: 1px; }
window .system-config-tabs, window .device-tabs { border-bottom: 1px solid #363a42; }
window button.system-config-tab, window button.device-tab {
    min-width: 0; min-height: 36px; padding: 3px 16px; border: 0;
    border-bottom: 2px solid transparent; background: transparent; border-radius: 0;
    color: #adb4c0; font-size: 13px; font-weight: 700; box-shadow: none;
}
window button.system-config-tab:hover, window button.device-tab:hover { background: #17181d; color: white; }
window button.system-config-tab.selected, window button.device-tab:checked {
    background: linear-gradient(180deg, transparent, rgba(255,51,79,.13));
    color: #fff; border-bottom-color: #ff334f;
}
window .applications-panel, window .device-details-section, window .device-details-overview,
window .resource-toolbar, window .gpu-device-header, window .battery-preview-panel,
window .battery-live-footer, window .lighting-effects-panel, window .lighting-settings,
window button.control-button, window button.gpu-mode-card, window button.battery-mode-card {
    background: linear-gradient(115deg, #15171b, #0c0d10);
    padding: 15px; border: 1px solid #383c43; border-radius: 4px; box-shadow: none;
}
window button.control-button:hover, window button.gpu-mode-card:hover, window button.battery-mode-card:hover {
    background: #1c1e23; border-color: #646a75;
}
window button.gpu-mode-card.active, window button.battery-mode-card.active {
    background: linear-gradient(108deg, #30131b, #140f14);
    box-shadow: inset 3px 0 #ff334f; border-color: #e33853;
}
window .control-title, window .battery-mode-title, window .gpu-device-title { font-size: 15px; font-weight: 700; color: #f7f8fa; }
window .control-row { min-height: 44px; }
window .input-control { padding: 14px; background: #101115; border: 1px solid #33373d; border-radius: 4px; }
window .input-control switch:checked { background: #d52743; }
window .shortcut-value { color: #ff6379; font-weight: 800; font-size: 14px; margin-top: 10px; }
window button.control-button image { color: #ff6379; }
window .gpu-current-badge, window .chart-hint {
    background: #181a20; color: #eef1f5; padding: 7px 10px; border: 1px solid #424650;
    border-radius: 3px; font-size: 12px; font-weight: 700;
}
window .unavailable-controls { padding: 15px; color: #adb4c0; border: 1px solid #2a2d34; }
window .inactive-control { padding: 11px 6px; border-bottom: 1px solid #292b30; }
window .inactive-control image, window .inactive-control .control-title { color: #abb1bb; }
window .resource-toolbar { padding: 9px 12px; }
window button.resource-record-button {
    min-height: 32px; padding: 3px 20px; color: white; background: #c61d39; border: 1px solid #f03651;
    border-radius: 3px; font-weight: 700; box-shadow: none;
}
window button.resource-record-button:hover { background: #e32240; }
window .resource-monitor-frame { min-height: 350px; background: #090b10; border: 1px solid #383c43; border-radius: 4px; }
window .resource-chart-wrap { padding: 9px; }
window .resource-metrics-panel { padding: 14px 10px; background: #111317; border-left: 1px solid #343941; }
window .device-detail-value, window .resource-metric-value, window .device-process-value { font-size: 12px; color: #fafafa; }
window .device-detail-name, window .resource-metric-name { font-size: 12px; color: #adb4c0; }
window .application-row:hover { background: #22151a; }
window .gpu-mode-title { font-size: 18px; font-weight: 800; }
window .gpu-section-title { color: #ff3359; font-size: 20px; font-weight: 700; margin: 12px 0; }
window .gpu-mode-grid { margin: 0 4px; }
window button.gpu-mode-card {
    min-width: 0; min-height: 236px; padding: 18px 14px; border-radius: 2px;
    background: #090a0d; border: 1px solid #3d4149;
}
window button.gpu-mode-card:hover { background: #121419; border-color: #868992; }
window button.gpu-mode-card.active {
    background: linear-gradient(180deg, #2a0b18, #0f090e);
    border-color: #ff1253; box-shadow: inset 0 0 22px rgba(255,0,75,.17), 0 0 9px rgba(255,0,75,.12);
}
window .gpu-mode-card.active .gpu-mode-badge-icon { color: #ff4268; background: #260e19; }
window .gpu-mode-description { min-height: 66px; }
window .gpu-mode-status { min-height: 26px; }
window .gpu-mode-feedback { padding: 12px; border-left: 2px solid #ff3359; background: #101116; }
window button.gpu-mode-card:disabled { opacity: .65; }
window button.gpu-mode-card.pending { border-color: #efb65b; background: #211b12; }
window .gpu-mode-status, window .battery-mode-caption, window .battery-preview-heading,
window .battery-preview-badge, window .battery-live-key, window .battery-section-title {
    color: #a5adba; font-size: 10px; font-weight: 800; letter-spacing: 1px;
}
window .gpu-mode-card.pending .gpu-mode-status { color: #efb65b; }
window .gpu-mode-card.active .gpu-mode-status, window .battery-mode-card.active .battery-mode-radio,
window .battery-mode-card.active .battery-mode-caption { color: #ff6379; }
window .gpu-mode-badge-icon { background: #111317; color: #e1e4e9; padding: 2px; }
window .gpu-mode-feedback, window .battery-feedback, window .lighting-status { color: #c1c7d1; font-size: 12px; }
window .lighting-settings { min-width: 310px; }
window .lighting-effect-label { font-size: 11px; }
window .battery-mode-radio { font-size: 18px; color: #89919d; }
window .battery-mode-limit { font-size: 21px; color: #e8ebef; font-weight: 800; }
window .battery-limit-100 .battery-mode-limit { color: #ffbe48; }
window .battery-limit-80 .battery-mode-limit { color: #43cef5; }
window .battery-limit-60 .battery-mode-limit { color: #77e685; }
window .battery-visual-value { text-shadow: 0 2px 8px rgba(0,0,0,.8); font-size: 38px; font-weight: 800; color: white; }
window .battery-visual-label { font-size: 16px; font-weight: 700; }
window .battery-visual-hint { font-size: 11px; color: #a7aeba; }
window .battery-live-indicator { color: #72dcaa; font-size: 10px; font-weight: 800; }
window .battery-live-grid { margin-top: 8px; }
window .battery-live-item { padding: 5px 8px; border-left: 1px solid #353941; }
window .battery-live-value { font-size: 13px; font-weight: 700; }

/* Controls for the device and assistant workspaces. */
window .sidebar { background: #0b0c0f; padding: 8px 6px; border-right: 1px solid #292b31; }
window button.nav { padding: 2px 9px; min-height: 38px; border-radius: 2px; }
window button.nav:checked { background: linear-gradient(90deg, #42111e, #171016); border-left: 3px solid #ff2449; }
window button.nav:checked image { color: #ff526c; }
window .section-body .kicker { font-size: 10px; letter-spacing: 1.6px; font-weight: 800; color: #ff6078; }
window .section-body .readout { color: #fcfdff; font-size: 23px; font-weight: 800; }
window .suite-panel {
    background: linear-gradient(124deg, #1c1e25, #111217);
    border: 1px solid #343640; border-radius: 3px; padding: 17px;
}
window .suite-row { padding: 9px 0; }
window .suite-row:not(:first-child) { border-top: 1px solid #343640; }
window .suite-panel .control-title { font-size: 16px; }
window .section-body .control-state-text { font-size: 14px; color: #e1e3ea; font-weight: 700; }
window .section-body button.suite-primary, window .section-body button.suite-action {
    min-height: 32px; padding: 3px 14px; border-radius: 2px;
    font-size: 12px; font-weight: 750; background: #23262e;
    border: 1px solid #474b58; box-shadow: none; color: #f9f9fa;
}
window .section-body button.suite-primary { background: #c81638; border-color: #fa3255; }
window .section-body button.suite-primary:hover { background: #e61a42; }
window .section-body button.suite-action:hover { background: #30333e; border-color: #7f8492; }
window .section-body button.suite-primary:disabled, window .section-body button.suite-action:disabled { opacity: .48; }
window .section-body entry, window .section-body dropdown > button {
    background: #101116; border-radius: 3px; border: 1px solid #393c45;
    padding: 4px 9px; min-height: 30px; color: #f3f4f7;
}
window .section-body flowboxchild { padding: 0; }
window .section-body .monitor-stat { padding: 12px 16px; border-top: 2px solid #fa254e; }
window .section-body .monitor-stat:nth-child(2) { border-top-color: #9b7bff; }
window .section-body .monitor-stat:nth-child(3) { border-top-color: #59cde5; }
window .section-body .monitor-stat:nth-child(4) { border-top-color: #fa9e53; }
window .monitor-stat .kicker { color: #adb3c1; }
window .section-body .shortcut-copy { padding: 10px 4px; }
window button.shortcut-gpu { background: linear-gradient(120deg, #21141d, #111218); border-top: 2px solid #ff3255; }
window button.shortcut-lighting { background: linear-gradient(120deg, #1d182b, #111218); border-top: 2px solid #9978ff; }
window button.shortcut-lighting .shortcut-value { color: #bdacff; }
window .section-body .lighting-effects-panel { background: linear-gradient(150deg, #15151d, #0d0d11); }
window .section-body button.lighting-effect-button:checked { border-color: #ff3a61; background: #361422; }
window .section-body button.battery-mode-card { padding: 15px 18px; }
window .section-body button.battery-limit-60.active { background: linear-gradient(110deg, #14271e, #0d1413); border-color: #58c17d; box-shadow: inset 3px 0 #58c17d; }
window .section-body button.battery-limit-80.active { background: linear-gradient(110deg, #112633, #0c131a); border-color: #37bee3; box-shadow: inset 3px 0 #37bee3; }
window .section-body button.battery-limit-100.active { background: linear-gradient(110deg, #302316, #161310); border-color: #f3ae49; box-shadow: inset 3px 0 #f3ae49; }
window .section-body .battery-mode-card.active .battery-mode-radio, window .section-body .battery-mode-card.active .battery-mode-caption { color: #f5f6fa; }
window .gpu-mode-card .gpu-symbol { color: #ccd2dd; }
window .gpu-mode-card.active .gpu-symbol { color: #ff365e; }
window .gpu-mode-card.pending .gpu-symbol { color: #efb65b; }
"""

CSS = CSS.replace(b"__CHASSIS__", (Path(__file__).resolve().parent / "art" / "chassis.jpg").as_uri().encode("ascii"))
CSS = CSS.replace(b"__FONT_FAMILY__", FONT_FAMILY.encode("ascii"))
for _role, _size in FONT_SIZES.items():
    _placeholder = f"__FONT_SIZE_{_role.upper()}__".encode("ascii")
    CSS = CSS.replace(_placeholder, str(_size).encode("ascii"))
