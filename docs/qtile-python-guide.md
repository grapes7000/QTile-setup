# Understanding the Python behind your qtile config

A guided walkthrough of *how* this configuration works, written to teach the
Python along the way. By the end you should understand not just what each file
does, but the general Python patterns it uses — dynamic imports, factory
functions, closures, decorators, `**kwargs` unpacking, optional dependencies —
and how you'd reuse those patterns in your own projects.

> **The single most important idea:** qtile's config is **not a settings file**.
> It's a real Python program that qtile imports. When qtile starts, it does the
> equivalent of `import config` and then reads specific variables out of it
> (`keys`, `groups`, `layouts`, `screens`, `mouse`, …). Anything Python can do —
> loops, functions, imports, conditionals — you can do to *build* those
> variables. That's why this setup can be modular and theme-driven.

---

## Table of contents

1. [How qtile loads your config](#1-how-qtile-loads-your-config)
2. [`config.py` — the entry point](#2-configpy--the-entry-point)
3. [`theme.py` — dynamic imports & validation](#3-themepy--dynamic-imports--validation)
4. [`themes/*.py` — data as code](#4-themespy--data-as-code)
5. [`modules/keys.py` — objects, lists, and the `lazy` pattern](#5-moduleskeyspy--objects-lists-and-the-lazy-pattern)
6. [`modules/groups.py` — comprehensions & factory functions](#6-modulesgroupspy--comprehensions--factory-functions)
7. [`modules/layouts.py` — dict unpacking with `**`](#7-moduleslayoutspy--dict-unpacking-with-)
8. [`modules/mouse.py` — importing from a sibling module](#8-modulesmousepy--importing-from-a-sibling-module)
9. [`modules/screens.py` — optional deps, helpers, and building UI in a loop](#9-modulesscreenspy--optional-deps-helpers-and-building-ui-in-a-loop)
10. [The Python patterns, and where else to use them](#10-the-python-patterns-and-where-else-to-use-them)

---

## 1. How qtile loads your config

When qtile launches it looks for `~/.config/qtile/config.py` and imports it as a
Python module. It then reads a fixed set of module-level names:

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
*compute* those values instead of hard-coding them. That's the whole design.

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

**`sys.path.insert(0, …)` — making our own files importable.**
`sys.path` is the list of directories Python searches when you write `import X`.
Normally the folder containing `config.py` isn't guaranteed to be on it (qtile
may import the config by file path). So we compute this file's own directory and
put it at the front of the search path:

- `__file__` is the path to the current file.
- `os.path.abspath(__file__)` makes it absolute (handles symlinks/relative runs).
- `os.path.dirname(...)` strips the filename, leaving the directory.
- `sys.path.insert(0, dir)` puts it first so our `theme` / `modules` win over any
  same-named packages elsewhere.

After that line, `from theme import ...` and `from modules.keys import ...`
resolve. This is a genuinely useful trick any time a script needs to import
helper files that live next to it.

> **`# noqa: E402`** just tells linters "yes, I know these imports aren't at the
> top of the file — that's intentional, they *must* come after the `sys.path`
> line." `E402` is the flake8 code for "module level import not at top of file".

**`keys += init_group_keys(mod)`** — `keys` is a list; `+=` extends it with more
`Key` objects returned by a function (see §6). We *build* the final keymap at
startup rather than typing every binding by hand.

**The plain flag assignments** (`follow_mouse_focus = True`, `wmname = "LG3D"`,
…) are exactly the module-level variables qtile reads. Nothing clever — just
values sitting at module scope.

**`@hook.subscribe.startup_once` — a decorator.**

```python
@hook.subscribe.startup_once
def autostart():
    script = os.path.join(os.path.dirname(os.path.abspath(__file__)), "autostart.sh")
    if os.path.isfile(script):
        subprocess.Popen([script])
```

A *decorator* is a function that takes another function and registers or wraps
it. `hook.subscribe.startup_once` tells qtile "call this function once, the first
time you start." We define `autostart()` and hand it to qtile via the `@` syntax.
`subprocess.Popen([script])` launches the shell script **without blocking** (it
returns immediately, unlike `subprocess.run`). Decorators + callbacks are how you
plug into most event systems (web frameworks, GUI toolkits, schedulers).

---

## 3. `theme.py` — dynamic imports & validation

This is the cleverest small file in the repo. It lets you switch the entire look
by editing one string, and it fails loudly if a theme is malformed.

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

**Dynamic import with `importlib`.** A normal `import themes.nord` hard-codes the
name. Here the name is a *variable*, so we use `importlib.import_module(f"themes.{name}")`.
The `f"..."` is an **f-string** — `f"themes.{name}"` with `name = "nord"` produces
the string `"themes.nord"`. This is how you load a plugin chosen at runtime
(think: `--driver postgres` picking `drivers.postgres`).

**`getattr(mod, "colors", {})`.** A module is just an object; its top-level names
are attributes. `getattr(obj, "x")` is the dynamic form of `obj.x`, and the third
argument is a default if the attribute is missing. So this safely reads the
theme's `colors` dict, defaulting to `{}` rather than crashing.

**Sets and set difference for validation.**
`set(colors)` turns the dict into a set of its keys. `REQUIRED_COLORS - set(colors)`
is **set difference**: "everything required that ISN'T present." If that result is
non-empty, keys are missing. This is a concise, order-independent way to check
"does this data have all the fields I need?" — far cleaner than a chain of `if`s.

**`raise SystemExit(...)` with a helpful message.** Instead of a cryptic
`KeyError` deep in the bar code later, we stop immediately with a message that
names the theme and the missing keys. `from exc` preserves the original error for
debugging (this is "exception chaining"). Failing early with a good message is a
habit worth copying.

**`colors, shape = load(...)` — tuple unpacking.** `load` returns two values as a
tuple `(colors, shape)`; the left side unpacks them into two names in one line.

---

## 4. `themes/*.py` — data as code

Each theme file is deliberately boring: two dictionaries.

```python
colors = { "bg": "#2e3440", "fg": "#eceff4", "accent": "#88c0d0", ... }
shape  = { "border_width": 2, "gap": 8, "radius": 10, "bar_height": 36, ... }
```

The lesson here is *separation of data and logic*. None of the theme files
contain behaviour — they're pure configuration. All the code that *uses* them
lives elsewhere and reads them by key (`colors["accent"]`). Because every theme
exposes the **same keys** (enforced by `theme.py`), any theme is a drop-in
replacement for any other. This "define a data contract, then supply many
interchangeable implementations of it" idea is everywhere in software (think
config profiles, database fixtures, or the Strategy pattern).

---

## 5. `modules/keys.py` — objects, lists, and the `lazy` pattern

```python
from libqtile.config import Key
from libqtile.lazy import lazy

mod = "mod4"
terminal = "kitty"

keys = [
    Key([mod], "Return", lazy.spawn(terminal), desc="Launch terminal"),
    Key([mod], "h", lazy.layout.left(), desc="Focus left"),
    ...
]
```

**`Key(...)` is a class constructor.** Each `Key(modifiers, key, action, desc=…)`
creates a `Key` *object*. `keys` is just a Python list of those objects. Adding a
binding = appending another `Key` to the list.

**The `lazy` object — describing an action without running it.**
`lazy.spawn("kitty")` does **not** launch kitty when the config loads. It builds a
small "do this later" object that qtile stores and only executes when you press
the key. This is called a *deferred* or *lazy* call. You can chain attributes to
name what to act on: `lazy.layout.left()`, `lazy.window.kill()`,
`lazy.spawn("...")`. The pattern (record an int/instruction now, execute later)
shows up in task queues, ORMs (query builders), and undo systems.

**Modifiers are a list**: `[mod]` or `[mod, "shift"]` — combining keys is just
putting more strings in the list.

Everything in this file is "build a list of objects." There's no magic; it's long
only because there are a lot of keys.

---

## 6. `modules/groups.py` — comprehensions & factory functions

```python
workspaces = [
    ("1", "󰈹"), ("2", ""), ("3", ""), ("4", ""), ("5", "󰙯"), ("6", ""),
]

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

**List comprehension.** `[Group(name, label=label) for name, label in workspaces]`
reads as "make a `Group` for each `(name, label)` pair in `workspaces`." It's the
compact equivalent of:

```python
groups = []
for name, label in workspaces:
    groups.append(Group(name, label=label))
```

The `for name, label in workspaces` part is **tuple unpacking in a loop**: each
item is a 2-tuple like `("1", "󰈹")`, and Python unpacks it straight into `name`
and `label`.

**Why `init_group_keys` is a function (a "factory").** The keybindings for
switching workspaces depend on the `mod` key, which is defined in `keys.py`.
Rather than hard-code 12 nearly identical `Key` lines, we generate them. The
function takes `mod` as a parameter and *returns a fresh list* of `Key` objects.
`config.py` then does `keys += init_group_keys(mod)`. A function that builds and
returns objects from parameters is a **factory function** — use it whenever you'd
otherwise copy-paste near-identical code with one thing changed.

**`enumerate(workspaces, start=1)`** gives you `(index, item)` pairs so you get a
running number (1,2,3…) without a manual counter. **`_label`** uses the common
convention that a leading underscore means "I have to unpack this but I'm not
going to use it." **`keys.extend([...])`** adds several items to the list at once
(vs `.append()` which adds one).

---

## 7. `modules/layouts.py` — dict unpacking with `**`

```python
from theme import colors, shape

_layout_defaults = {
    "border_focus":  colors["active"],
    "border_normal": colors["inactive"],
    "border_width":  shape["border_width"],
    "margin":        shape["gap"],
}

layouts = [
    layout.MonadTall(**_layout_defaults, single_border_width=0),
    layout.Columns(**_layout_defaults, border_on_single=False),
    layout.Max(**_layout_defaults),
    ...
]
```

**`**_layout_defaults` — dictionary unpacking into keyword arguments.** When you
call a function, `**somedict` spreads the dict out as `key=value` arguments. So

```python
layout.MonadTall(**_layout_defaults, single_border_width=0)
```

is exactly the same as writing:

```python
layout.MonadTall(
    border_focus=colors["active"],
    border_normal=colors["inactive"],
    border_width=shape["border_width"],
    margin=shape["gap"],
    single_border_width=0,
)
```

We define the shared styling **once** in `_layout_defaults` and splash it into
every layout, then add per-layout extras alongside. Change a border color in the
theme and *every* layout updates, because they all read the same dict. The
leading underscore in `_layout_defaults` signals "private to this module."

This is the counterpart to `**kwargs` in a function *definition*: `**` in a
definition *collects* extra keyword args into a dict; `**` in a *call* *expands*
a dict into keyword args.

**`floating_layout`** uses the same idea but also shows list spreading:
`float_rules=[*layout.Floating.default_float_rules, Match(...), Match(...)]`.
The `*` unpacks the default rules into a new list, then we add our own `Match`
rules after them — "keep the defaults and append mine."

---

## 8. `modules/mouse.py` — importing from a sibling module

```python
from modules.keys import mod

mouse = [
    Drag([mod], "Button1", lazy.window.set_position_floating(),
         start=lazy.window.get_position()),
    Drag([mod], "Button3", lazy.window.set_size_floating(),
         start=lazy.window.get_size()),
    Click([mod], "Button2", lazy.window.bring_to_front()),
]
```

Short, but it demonstrates **DRY** (Don't Repeat Yourself): `mod` is defined in
one place (`keys.py`) and *imported* wherever else it's needed, instead of being
redefined. If you ever change `mod` from Super to Alt, you change it once and both
keyboard and mouse bindings follow. Same `lazy` deferred-action pattern as the
keys; `Drag`/`Click` are just more object constructors collected into a list.

---

## 9. `modules/screens.py` — optional deps, helpers, and building UI in a loop

This is the biggest module. A few patterns worth studying:

**Optional dependency with `try/except ImportError`.**

```python
try:
    from qtile_extras import widget
    from qtile_extras.widget.decorations import RectDecoration
    HAS_EXTRAS = True
except ImportError:
    from libqtile import widget
    HAS_EXTRAS = False
```

The pretty rounded "pill" widgets come from the optional `qtile-extras` package.
Rather than *require* it, we try to import it; if that fails we fall back to
qtile's built-in `widget` and set a flag. Later code checks `HAS_EXTRAS` to decide
whether to draw decorations. This "use it if it's installed, degrade gracefully if
not" pattern is how libraries stay usable across environments (e.g. "use `orjson`
if available, else the stdlib `json`").

**A small helper that returns different things based on state.**

```python
def pill(bg):
    if not HAS_EXTRAS:
        return []
    return [RectDecoration(colour=bg, radius=shape["radius"], filled=True, ...)]
```

`pill()` returns an empty list when decorations aren't available, or a
one-element list describing the rounded background when they are. Because widgets
accept `decorations=[]` happily, the calling code doesn't need its own `if` at
every widget — the helper absorbs the difference. Pushing conditional logic into
a helper keeps the main code readable.

**`widget_defaults` as shared config.**

```python
widget_defaults = dict(font=shape["font"], fontsize=shape["fontsize"],
                       padding=shape["widget_padding"], foreground=colors["fg"])
extension_defaults = widget_defaults.copy()
```

qtile applies `widget_defaults` to every widget that doesn't override them.
`.copy()` makes `extension_defaults` an independent dict with the same starting
values — important because mutating one shouldn't affect the other (dicts are
*references*; without `.copy()` they'd be the same object).

**Building a list of widgets, then a runtime `if` that inserts more.** The
`build_widgets()` function assembles `left` and `right` lists of widget objects
and returns `left + right` (list concatenation). Notice the battery block:

```python
if os.path.isdir("/sys/class/power_supply") and any(
        b.startswith("BAT") for b in os.listdir("/sys/class/power_supply")):
    battery = [ ... widget.Battery(...) ... ]
    right[-4:-4] = battery
```

- `any(b.startswith("BAT") for b in os.listdir(...))` is a **generator expression**
  inside `any()` — it returns `True` as soon as any file name starts with `BAT`,
  i.e. "does this machine have a battery?" Desktops skip the widget automatically.
- `right[-4:-4] = battery` is **slice assignment**: assigning a list into an empty
  slice *inserts* those items at that position (4 from the end, just before the
  systray cluster) without removing anything. It's a compact "splice this list in
  here."

**Wrapping construction in functions** (`build_widgets`, `build_screens`) means
the work runs when called, and any error points at a clear line — easier to reason
about than a giant top-level expression.

---

## 10. The Python patterns, and where else to use them

Everything above is general Python. Here's the transferable toolkit:

| Pattern | In this repo | Reuse it for |
|---|---|---|
| **Split a program into modules + a thin entry point** | `config.py` imports `modules/*` | Any app that outgrows one file |
| **`sys.path` + `__file__`** to import neighbours | top of `config.py` | Scripts that ship helper files |
| **Dynamic import (`importlib`, f-string name)** | `theme.load()` | Plugin systems, "pick a backend by name" |
| **`getattr(obj, name, default)`** | reading `colors`/`shape` off a module | Optional attributes, reflection |
| **Set difference for validation** | `REQUIRED - set(data)` | Checking required fields/columns |
| **Fail fast with `raise SystemExit(msg)`** | bad/missing theme | CLIs, config loaders |
| **Data as code (plain dicts)** | `themes/*.py` | Config profiles, fixtures, presets |
| **List comprehension** | `groups = [Group(...) for ...]` | Transforming any collection |
| **Factory function returning objects** | `init_group_keys(mod)` | Generating repetitive objects |
| **`enumerate`, tuple unpacking** | group loop | Numbered iteration, pair data |
| **`**dict` unpacking into kwargs** | `layout.MonadTall(**defaults, ...)` | Shared settings across calls |
| **`*list` spreading** | `[*defaults, Match(...)]` | Extend-without-mutate |
| **Import shared constants (DRY)** | `mod` imported into `mouse.py` | One source of truth |
| **Optional dependency `try/except ImportError`** | `qtile_extras` | Graceful feature degradation |
| **Helper that hides a conditional** | `pill()` | Keeping call sites clean |
| **Decorator to register a callback** | `@hook.subscribe.startup_once` | Event/hook systems, web routes |
| **`any()` + generator expression** | battery detection | "does any item match?" checks |
| **Slice assignment to insert** | `right[-4:-4] = battery` | Splicing lists |

### Try it yourself

1. **Add a workspace.** Append a `("7", "")` tuple to `workspaces` in
   `groups.py`. Reload with `Mod+Ctrl+r`. Notice you didn't touch keybindings —
   `init_group_keys` generated them from the list. *(Factory function in action.)*
2. **Add a keybinding.** Add one `Key([mod], "w", lazy.spawn("firefox"))` to the
   `keys` list in `keys.py`. *(List of objects.)*
3. **Make a theme.** Copy `themes/nord.py` to `themes/mytheme.py`, change some hex
   values, set `ACTIVE_THEME = "mytheme"`. If you delete a key, watch `theme.py`
   stop you with a clear error. *(Data contract + validation.)*
4. **Break something on purpose.** In a theme, rename `"accent"` to `"acccent"`
   and reload — read the `SystemExit` message. Understanding error output is half
   of learning a codebase.

Read the files alongside this guide — they now carry teaching comments that point
out these same ideas inline.
