"""The front ends' themes: orgwarrior-web's style.css has the same colors
(a test there compares them), the terminal app draws with these."""

# family: (label, light, dark)
FAMILIES = {
    "modus": ("Modus Tinted", "modus-operandi-tinted", "modus-vivendi-tinted"),
    "gruvbox": ("Gruvbox", "gruvbox-light", "gruvbox-dark"),
    "dracula": ("Dracula", None, "dracula"),
    "nord": ("Nord", None, "nord"),
    "solarized": ("Solarized", "solarized-light", "solarized-dark"),
}


def _theme(bg, fg, muted, line, chip, accent, ansi):
    """BG.. as named; ANSI, the 16 colors [colors] names, as c0..c15."""
    return {"bg": bg, "fg": fg, "muted": muted, "line": line, "chip": chip, "accent": accent,
            **{f"c{n}": c for n, c in enumerate(ansi.split())}}


THEMES = {
    "modus-operandi-tinted": _theme(
        "#fbf7f0", "#000000", "#595959", "#dfd5cf", "#efe9dd", "#0031a9",
        "#000000 #a60000 #006800 #6f5500 #0031a9 #721045 #005e8b #595959 "
        "#595959 #d00000 #008900 #808000 #0000b0 #dd22dd #008899 #000000"),
    "modus-vivendi-tinted": _theme(
        "#0d0e1c", "#ffffff", "#989898", "#2b3045", "#1d2235", "#2fafff",
        "#989898 #ff5f59 #44bc44 #d0bc00 #2fafff #feacd0 #00d3d0 #ffffff "
        "#989898 #ff5f5f #44df44 #efef00 #338fff #ff66ff #00eff0 #ffffff"),
    "gruvbox-light": _theme(
        "#fbf1c7", "#3c3836", "#7c6f64", "#ebdbb2", "#f2e5bc", "#076678",
        "#3c3836 #9d0006 #79740e #b57614 #076678 #8f3f71 #427b58 #7c6f64 "
        "#928374 #cc241d #98971a #d79921 #458588 #b16286 #689d6a #3c3836"),
    "gruvbox-dark": _theme(
        "#282828", "#ebdbb2", "#a89984", "#3c3836", "#32302f", "#83a598",
        "#928374 #fb4934 #b8bb26 #fabd2f #83a598 #d3869b #8ec07c #d5c4a1 "
        "#a89984 #fb4934 #b8bb26 #fabd2f #83a598 #d3869b #8ec07c #fbf1c7"),
    "dracula": _theme(
        "#282a36", "#f8f8f2", "#8a94c4", "#44475a", "#343746", "#bd93f9",
        "#6272a4 #ff5555 #50fa7b #f1fa8c #bd93f9 #ff79c6 #8be9fd #f8f8f2 "
        "#6272a4 #ff6e6e #69ff94 #ffffa5 #d6acff #ff92df #a4ffff #ffffff"),
    "nord": _theme(
        "#2e3440", "#d8dee9", "#8a93a6", "#3b4252", "#3b4252", "#88c0d0",
        "#7b88a1 #bf616a #a3be8c #ebcb8b #81a1c1 #b48ead #88c0d0 #e5e9f0 "
        "#7b88a1 #d08770 #a3be8c #ebcb8b #5e81ac #b48ead #8fbcbb #eceff4"),
    "solarized-light": _theme(
        "#fdf6e3", "#586e75", "#93a1a1", "#eee8d5", "#eee8d5", "#268bd2",
        "#073642 #dc322f #859900 #b58900 #268bd2 #d33682 #2aa198 #93a1a1 "
        "#657b83 #cb4b16 #859900 #b58900 #268bd2 #6c71c4 #2aa198 #073642"),
    "solarized-dark": _theme(
        "#002b36", "#93a1a1", "#657b83", "#073642", "#073642", "#268bd2",
        "#586e75 #dc322f #859900 #b58900 #268bd2 #d33682 #2aa198 #eee8d5 "
        "#839496 #cb4b16 #859900 #b58900 #268bd2 #6c71c4 #2aa198 #fdf6e3"),
}
