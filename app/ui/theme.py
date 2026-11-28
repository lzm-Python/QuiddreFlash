"""Dark theme, tuned to the violet icon."""

BG = "#0F0C1B"
SURFACE = "#171227"
SURFACE_2 = "#1F1836"
SURFACE_3 = "#251D40"
BORDER = "#2D2450"
TEXT = "#EDEAF7"
MUTED = "#9A91B8"
ACCENT = "#8B5CF6"
ACCENT_SOFT = "#A78BFA"
INFO = "#22D3EE"
OK = "#34D399"
WARN = "#F59E0B"

QSS = """
QWidget {
    background: %(bg)s;
    color: %(text)s;
    font-family: "Microsoft YaHei UI", "Segoe UI", "Microsoft YaHei";
    font-size: 13px;
}

#Header {
    background: %(surface)s;
    border-bottom: 1px solid %(border)s;
}

#BrandTitle {
    font-size: 20px;
    font-weight: 600;
    letter-spacing: 0.5px;
    background: transparent;
}

#BrandSub {
    font-size: 11px;
    color: %(muted)s;
    background: transparent;
}

#SectionTitle {
    font-size: 12px;
    color: %(muted)s;
    letter-spacing: 1px;
    background: transparent;
}

#Card {
    background: %(surface)s;
    border: 1px solid %(border)s;
    border-radius: 14px;
}

#Card:hover {
    background: %(surface_2)s;
    border: 1px solid #3C3168;
}

#Card[selected="true"] {
    background: %(surface_2)s;
    border: 1px solid %(accent)s;
}

#Badge {
    border-radius: 10px;
    background: %(surface_3)s;
    color: %(accent_soft)s;
    font-size: 11px;
    font-weight: 600;
}

#CardName {
    font-size: 14px;
    font-weight: 600;
    background: transparent;
}

#CardDesc {
    font-size: 11px;
    color: %(muted)s;
    background: transparent;
}

#ModePill {
    border-radius: 8px;
    padding: 2px 8px;
    font-size: 11px;
    background: #24203A;
    color: %(text)s;
}

#ModePill[level="ok"] {
    background: rgba(52, 211, 153, 0.16);
    color: %(ok)s;
}

#ModePill[level="warn"] {
    background: rgba(245, 158, 11, 0.16);
    color: %(warn)s;
}

#ModePill[level="info"] {
    background: rgba(34, 211, 238, 0.16);
    color: %(info)s;
}

#ModePill[level="muted"] {
    background: #24203A;
    color: %(muted)s;
}

#PrimaryButton {
    background: %(accent)s;
    border: none;
    border-radius: 8px;
    padding: 7px 16px;
    font-weight: 600;
    color: #FFFFFF;
}

#PrimaryButton:hover {
    background: %(accent_soft)s;
}

#GhostButton {
    background: %(surface_2)s;
    border: 1px solid %(border)s;
    border-radius: 8px;
    padding: 7px 14px;
}

#GhostButton:hover {
    border: 1px solid %(accent)s;
}

#DetailPanel {
    background: %(surface)s;
    border: 1px solid %(border)s;
    border-radius: 14px;
}

#DetailName {
    font-size: 22px;
    font-weight: 600;
    background: transparent;
}

#DetailDesc {
    font-size: 12px;
    color: %(muted)s;
    background: transparent;
}

#FieldLabel {
    color: %(muted)s;
    font-size: 12px;
    background: transparent;
}

#FieldValue {
    font-size: 12px;
    background: transparent;
}

#ValueMono {
    font-family: "Cascadia Mono", "Consolas", "Segoe UI";
    font-size: 12px;
    background: transparent;
}

#Hairline {
    background: %(border)s;
    max-height: 1px;
    min-height: 1px;
    border: none;
}

#EmptyTitle {
    font-size: 15px;
    color: %(text)s;
    background: transparent;
}

#EmptyHint {
    font-size: 12px;
    color: %(muted)s;
    background: transparent;
}

#StatusBar {
    background: %(surface)s;
    border-top: 1px solid %(border)s;
    color: %(muted)s;
    font-size: 11px;
}

QScrollArea {
    border: none;
    background: transparent;
}

QScrollBar:vertical {
    background: transparent;
    width: 8px;
    margin: 2px;
}

QScrollBar::handle:vertical {
    background: #3A2F60;
    border-radius: 4px;
    min-height: 30px;
}

QScrollBar::handle:vertical:hover {
    background: %(accent)s;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0;
}

QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {
    background: transparent;
}

QSplitter::handle {
    background: transparent;
    width: 12px;
}
""" % {
    "bg": BG,
    "surface": SURFACE,
    "surface_2": SURFACE_2,
    "surface_3": SURFACE_3,
    "border": BORDER,
    "text": TEXT,
    "muted": MUTED,
    "accent": ACCENT,
    "accent_soft": ACCENT_SOFT,
    "info": INFO,
    "ok": OK,
    "warn": WARN,
}
