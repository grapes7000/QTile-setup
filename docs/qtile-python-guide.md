---
title: Understanding the Python Behind qtile
aliases:
  - qtile Python Guide
  - qtile config Python
  - Learning Python through qtile
tags:
  - python
  - python/learning
  - linux/qtile
  - dotfiles
  - config-as-code
created: 2026-07-22
source: "QTile-setup repo — qtile/"
up:
  - "[[Python MOC]]"
  - "[[Linux Ricing MOC]]"
---

# Understanding the Python Behind qtile

A guided walkthrough of *how* this [[qtile]] configuration works, written to teach
the [[Python]] along the way. By the end you should understand not just what each
file does, but the general patterns it uses — and how you'd reuse them in your
own projects.

> [!important] The single most important idea
> qtile's config is **not a settings file**. It's a real Python program that
> qtile imports. On start, qtile effectively does `import config` and reads
> specific variables out of it (`keys`, `groups`, `layouts`, `screens`,
> `mouse`, …). Anything Python can do — loops, functions, imports, conditionals
> — you can do to *build* those variables. See [[Configuration as Code]].

> [!info] Concepts covered (for your graph)
> [[Python Modules and Imports]] · [[sys.path]] · [[Dynamic Imports in Python]] ·
> [[f-strings]] · [[getattr]] · [[Python Sets]] · [[Tuple Unpacking]] ·
> [[List Comprehensions]] · [[Factory Functions]] · [[Python Decorators]] ·
> [[args and kwargs|kwargs]] · [[Dictionary Unpacking]] · [[Iterable Unpacking]] ·
> [[Generator Expressions]] · [[Exception Handling in Python]] ·
> [[DRY Principle]] · [[Deferred Execution]] · [[Slicing in Python]]

---

## Table of contents

1. [[#1 How qtile loads your config]]
2. [[#2 `config.py` — the entry point]]
3. [[#3 `theme.py` — dynamic imports & validation]]
4. [[#4 `themes/*.py` — data as code]]
5. [[#5 `modules/keys.py` — objects, lists, and the `lazy` pattern]]
6. [[#6 `modules/groups.py` — comprehensions & factory functions]]
7. [[#7 `modules/layouts.py` — dict unpacking with `**`]]
8. [[#8 `modules/mouse.py` — importing from a sibling module]]
9. [[#9 `modules/screens.py` — optional deps, helpers, building UI in a loop]]
10. [[#10 The patterns, and where else to use them]]

---

## 1. How qtile loads your config

When qtile launches it looks for `~/.config/qtile/config.py` and imports it as a
Python module (see [[Python Modules and Imports]]). It then reads a fixed set of
module-level names:

| Variable qtile reads | Type it expects | Built in this repo by |
|---|---|---|
| `keys` | list of `Key` | `modules/keys.py` (+ group keys) |
| `groups` | list of `Group` | `modules/groups.py` |
| `layouts` | list of layout objects | `modules/layouts.py` |
| `floating_layout` | a `Floating` layout | `modules/layouts.py` |
| `screens` | list of `Screen` | `modules/screens.py` |
| `mouse` | list of `Click`/`Drag` | `modules/mouse.py` |
| `widget_defaults`, `extension_defaults` | dict | `modules/screens.py` |
| assorted flags (`follow_mouse_focus`, …) | bool/str | `config.py` |

Because it's just an import, we're free to *split the work across files* and
*compute* those values instead of hard-coding them. That's the whole design —
a small application of [[Separation of Concerns]].

---

## 2. `config.py` — the entry point

```python
import os
import subprocess
import sys

from libqtile import hook

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from theme import colors, shape                       # noqa: E402
from modules.keys import keys, mod                     # noqa: E402
from modules.groups import groups, init_group_keys     # noqa: E402
...
keys += init_group_keys(mod)
```

### `sys.path.insert(0, …)` — making our own files importable

`sys.path` (see [[sys.path]]) is the list of directories Python searches when you
write `import X`. Normally the folder containing `config.py` isn't guaranteed to
be on it. So we compute this file's own directory and put it at the front:

- `__file__` is the path to the current file.
- `os.path.abspath(__file__)` makes it absolute (handles symlinks/relative runs).
- `os.path.dirname(...)` strips the filename, leaving the directory.
- `sys.path.insert(0, dir)` puts it first so our `theme` / `modules` win.

After that line, `from theme import ...` resolves. A genuinely useful trick any
time a script imports helper files next to it. Related: [[Python Packages and __init__.py]].

> [!note] `# noqa: E402`
> Tells linters "yes, these imports aren't at the top of the file — that's
> intentional, they must come after the `sys.path` line." `E402` is the flake8
> code for "module level import not at top of file." See [[Linting Python]].

### `keys += init_group_keys(mod)`

`keys` is a list; `+=` extends it with more `Key` objects returned by a function
(see [[#6 `modules/groups.py` — comprehensions & factory functions]]). We *build*
the final keymap at startup rather than typing every binding by hand.

### `@hook.subscribe.startup_once` — a decorator

```python
@hook.subscribe.startup_once
def autostart():
    script = os.path.join(os.path.dirname(os.path.abspath(__file__)), "autostart.sh")
    if os.path.isfile(script):
        subprocess.Popen([script])
```

A [[Python Decorators|decorator]] is a function that takes another function and
registers or wraps it. `hook.subscribe.startup_once` tells qtile "call this once,
the first time you start." `subprocess.Popen([script])` launches the script
**without blocking** (unlike `subprocess.run`). Decorators + callbacks are how you
plug into most event systems — see [[Callbacks and Event Hooks]] and
[[Observer Pattern]].

---

## 3. `theme.py` — dynamic imports & validation

The cleverest small file in the repo: switch the whole look by editing one
string, and fail loudly if a theme is malformed.

```python
import importlib

ACTIVE_THEME = "catppuccin_mocha"

REQUIRED_COLORS = { "bg", "bg_alt", ... , "urgent" }
REQUIRED_SHAPE  = { "border_width", ... , "icon_font" }

def load(name: str):
    try:
        mod = importlib.import_module(f"themes.{name}")
    except ModuleNotFoundError as exc:
        raise SystemExit(f"[theme] Unknown theme '{name}'. ...") from exc

    colors = getattr(mod, "colors", {})
    shape  = getattr(mod, "shape", {})

    missing_c = REQUIRED_COLORS - set(colors)
    missing_s = REQUIRED_SHAPE  - set(shape)
    if missing_c or missing_s:
        raise SystemExit(f"[theme] Theme '{name}' is missing keys — ...")
    return colors, shape

colors, shape = load(ACTIVE_THEME)
```

- **[[Dynamic Imports in Python]].** A normal `import themes.nord` hard-codes the
  name. Here the name is a *variable*, so we use `importlib.import_module(...)`
  with an [[f-strings|f-string]]: `f"themes.{name}"` with `name = "nord"` builds
  `"themes.nord"`. This is how you load a plugin chosen at runtime — the germ of a
  [[Plugin Architecture]].
- **[[getattr]]`(mod, "colors", {})`.** A module is just an object; its top-level
  names are attributes. `getattr(obj, "x", default)` is the dynamic form of
  `obj.x` with a fallback. See [[Reflection in Python]].
- **[[Python Sets|Set]] difference for validation.** `REQUIRED_COLORS - set(colors)`
  is "everything required that ISN'T present." A concise, order-independent
  "does this data have all the fields I need?" check. See [[Set Operations]].
- **`raise SystemExit(...)`** — [[Fail Fast]] with a clear message instead of a
  cryptic `KeyError` later. `from exc` is [[Exception Chaining]].
- **`colors, shape = load(...)`** — [[Tuple Unpacking]] of the returned tuple.

> [!tip] Try breaking it
> In a theme, rename `"accent"` to `"acccent"` and reload — read the `SystemExit`
> message. Understanding error output is half of learning a codebase. See
> [[Reading Python Tracebacks]].

---

## 4. `themes/*.py` — data as code

Each theme file is deliberately boring: two dictionaries.

```python
colors = { "bg": "#2e3440", "fg": "#eceff4", "accent": "#88c0d0", ... }
shape  = { "border_width": 2, "gap": 8, "radius": 10, "bar_height": 36, ... }
```

The lesson is *[[Separating Data from Logic|separation of data and behaviour]]*.
Theme files contain no logic — pure configuration. Everything that *uses* them
reads by key (`colors["accent"]`). Because every theme exposes the **same keys**
(a [[Data Contract]] enforced by `theme.py`), any theme is a drop-in replacement
for any other. This idea underpins config profiles, test fixtures, and the
[[Strategy Pattern]].

---

## 5. `modules/keys.py` — objects, lists, and the `lazy` pattern

```python
keys = [
    Key([mod], "Return", lazy.spawn("kitty"), desc="Launch terminal"),
    Key([mod], "h", lazy.layout.left(), desc="Focus left"),
    ...
]
```

- **`Key(...)` is a class constructor.** Each call creates a `Key` object; `keys`
  is a plain list of them. Adding a binding = appending a `Key`. See
  [[Classes and Objects in Python]].
- **The `lazy` object — [[Deferred Execution]].** `lazy.spawn("kitty")` does NOT
  launch kitty when the config loads; it builds a "do this later" object qtile
  runs on keypress. You chain attributes to name the target:
  `lazy.layout.left()`, `lazy.window.kill()`. The record-now/run-later idea also
  drives task queues, ORMs ([[Query Builder Pattern]]), and undo systems.
- **Modifiers are a list**: `[mod]` or `[mod, "shift"]`.

---

## 6. `modules/groups.py` — comprehensions & factory functions

```python
workspaces = [("1", "󰈹"), ("2", ""), ("3", ""), ...]

groups = [Group(name, label=label) for name, label in workspaces]

def init_group_keys(mod: str):
    keys = []
    for index, (name, _label) in enumerate(workspaces, start=1):
        keys.extend([
            Key([mod], str(index), lazy.group[name].toscreen(), ...),
            Key([mod, "shift"], str(index), lazy.window.togroup(name, switch_group=True), ...),
        ])
    return keys
```

- **[[List Comprehensions|List comprehension]].** `[Group(name, label=label) for
  name, label in workspaces]` = "make a `Group` for each pair." The
  `for name, label in workspaces` part is [[Iterable Unpacking|tuple unpacking]]
  in a loop.
- **[[Factory Functions|Factory function]].** The switch/move keys depend on
  `mod`, so instead of hand-writing ~12 near-identical `Key` lines we *generate*
  them: `init_group_keys(mod)` takes a parameter and returns a fresh list.
  `config.py` does `keys += init_group_keys(mod)`. Use this whenever you'd
  copy-paste code with one thing changed — a small dose of [[DRY Principle]].
- **`enumerate(workspaces, start=1)`** yields `(index, item)` pairs, giving the
  1..6 number keys without a manual counter. **`_label`** — the leading
  underscore is the [[Python Naming Conventions|convention]] for "unpacked but
  unused." **`.extend()`** adds several items (vs `.append()` = one).

> [!example] Exercise — add a workspace
> Append `("7", "")` to `workspaces` and reload (`Mod+Ctrl+r`). You didn't touch
> keybindings — the factory generated them. That's the payoff of computing config.

---

## 7. `modules/layouts.py` — dict unpacking with `**`

```python
_layout_defaults = {
    "border_focus":  colors["active"],
    "border_normal": colors["inactive"],
    "border_width":  shape["border_width"],
    "margin":        shape["gap"],
}

layouts = [
    layout.MonadTall(**_layout_defaults, single_border_width=0),
    layout.Columns(**_layout_defaults, border_on_single=False),
    ...
]
```

**[[Dictionary Unpacking]] with `**`.** In a *call*, `**somedict` spreads the dict
into `key=value` arguments. So `layout.MonadTall(**_layout_defaults,
single_border_width=0)` is the same as writing all four theme kwargs plus the
extra by hand. Define shared styling **once**, splash it into every layout, and a
single theme change restyles them all.

> [!note] `**` in a call vs a definition
> In a *definition*, `**kwargs` *collects* extra keyword args into a dict; in a
> *call*, `**dict` *expands* a dict into keyword args. Two sides of the same coin
> — see [[args and kwargs]].

**`floating_layout`** also shows list spreading:
`float_rules=[*layout.Floating.default_float_rules, Match(...), ...]`. The `*`
unpacks the defaults into a new list, then we append ours — "keep the defaults,
add mine." See [[Iterable Unpacking]].

---

## 8. `modules/mouse.py` — importing from a sibling module

```python
from modules.keys import mod

mouse = [
    Drag([mod], "Button1", lazy.window.set_position_floating(), start=lazy.window.get_position()),
    ...
]
```

Short, but it's [[DRY Principle|DRY]] in action: `mod` is defined once in
`keys.py` and *imported* wherever needed. Change it from Super to Alt in one place
and both keyboard and mouse bindings follow — a [[Single Source of Truth]]. Same
`lazy` [[Deferred Execution|deferred-action]] pattern as the keys.

---

## 9. `modules/screens.py` — optional deps, helpers, building UI in a loop

The biggest module; a few patterns worth studying.

### Optional dependency with `try/except ImportError`

```python
try:
    from qtile_extras import widget
    from qtile_extras.widget.decorations import RectDecoration
    HAS_EXTRAS = True
except ImportError:
    from libqtile import widget
    HAS_EXTRAS = False
```

The rounded "pill" widgets come from the optional `qtile-extras` package. We
*try* to import it; on failure we fall back to qtile's built-in `widget` and set a
flag. "Use it if installed, degrade gracefully if not" — an [[Optional Dependencies|optional dependency]],
built on [[Exception Handling in Python]] and [[EAFP vs LBYL|EAFP]].

### A helper that hides a conditional

```python
def pill(bg):
    if not HAS_EXTRAS:
        return []
    return [RectDecoration(colour=bg, radius=shape["radius"], filled=True, ...)]
```

`pill()` returns `[]` when decorations aren't available, or a one-element list
when they are. Since widgets accept `decorations=[]` happily, the calling code
needs no `if` at every widget — the helper absorbs the difference. Pushing
branching into a helper keeps call sites clean (see [[Encapsulation]]).

### `widget_defaults` and `.copy()`

```python
widget_defaults = dict(font=shape["font"], fontsize=shape["fontsize"], ...)
extension_defaults = widget_defaults.copy()
```

`.copy()` makes an *independent* dict with the same values — important because
dicts are [[References and Mutability in Python|references]]; without `.copy()`
both names would point at the same object and mutating one would change the other.

### Building a list, then a runtime insert

```python
if os.path.isdir("/sys/class/power_supply") and any(
        b.startswith("BAT") for b in os.listdir("/sys/class/power_supply")):
    battery = [ ... widget.Battery(...) ... ]
    right[-4:-4] = battery
```

- `any(b.startswith("BAT") for b in ...)` is a [[Generator Expressions|generator
  expression]] in `any()` — returns `True` as soon as a battery is found, so
  desktops skip the widget automatically.
- `right[-4:-4] = battery` is [[Slicing in Python|slice assignment]]: assigning a
  list into an empty slice *inserts* those items without removing anything.

Wrapping construction in `build_widgets()` / `build_screens()` means errors point
at a clear line rather than a giant top-level expression. See [[Guard Clauses]].

---

## 10. The patterns, and where else to use them

| Pattern | In this repo | Reuse it for |
|---|---|---|
| [[Separation of Concerns\|Modules + thin entry point]] | `config.py` imports `modules/*` | Any app that outgrows one file |
| [[sys.path]] + `__file__` | top of `config.py` | Scripts that ship helper files |
| [[Dynamic Imports in Python]] | `theme.load()` | Plugin systems, pick-a-backend |
| [[getattr]] | reading `colors`/`shape` | Optional attributes, reflection |
| [[Set Operations\|Set difference for validation]] | `REQUIRED - set(data)` | Checking required fields/columns |
| [[Fail Fast]] with `SystemExit` | bad/missing theme | CLIs, config loaders |
| [[Data Contract\|Data as code]] | `themes/*.py` | Config profiles, fixtures |
| [[List Comprehensions]] | `groups = [...]` | Transforming any collection |
| [[Factory Functions]] | `init_group_keys(mod)` | Generating repetitive objects |
| [[Dictionary Unpacking\|**dict unpacking]] | `MonadTall(**defaults, ...)` | Shared settings across calls |
| [[Iterable Unpacking\|*list spreading]] | `[*defaults, Match(...)]` | Extend-without-mutate |
| [[Single Source of Truth]] | `mod` imported into `mouse.py` | One place to change a value |
| [[Optional Dependencies]] | `qtile_extras` | Graceful feature degradation |
| [[Python Decorators]] | `@hook.subscribe.startup_once` | Event/hook systems, web routes |
| [[Generator Expressions]] + `any()` | battery detection | "does any item match?" |
| [[Slicing in Python\|Slice assignment]] | `right[-4:-4] = battery` | Splicing lists |

> [!example]- Try it yourself (click to expand)
> 1. **Add a workspace** — append a tuple to `workspaces` in `groups.py`, reload.
>    Keybindings follow automatically ([[Factory Functions]]).
> 2. **Add a keybinding** — one `Key([mod], "w", lazy.spawn("firefox"))` in the
>    `keys` list ([[Classes and Objects in Python|list of objects]]).
> 3. **Make a theme** — copy `themes/nord.py` → `themes/mytheme.py`, tweak hex
>    values, set `ACTIVE_THEME = "mytheme"` ([[Data Contract]]).
> 4. **Break it on purpose** — rename a color key and read the `SystemExit`
>    ([[Reading Python Tracebacks]]).

---

## See also

- [[qtile]] — the window manager these files configure
- [[Python MOC]] · [[Linux Ricing MOC]] — parent maps of content
- [[Configuration as Code]] — the guiding idea behind this whole setup
- [[Dotfiles]] — how these configs are versioned and symlinked
- Source: the `qtile/` files in the QTile-setup repo carry inline teaching
  comments that point back to these sections.
