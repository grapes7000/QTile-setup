"""Regression checks: python -m unittest discover -s tests -v.

All writes target copied repositories and temporary user directories. External
package, download, session and desktop commands are replaced with test doubles.
"""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class SetupTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="qtile-setup-test-")
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.repo = self.base / "repo with spaces"
        shutil.copytree(ROOT, self.repo, ignore=shutil.ignore_patterns(".git", "__pycache__"))
        self.user = self.base / "user"
        self.user.mkdir()
        self.bin = self.base / "bin"
        self.bin.mkdir()
        self.env = os.environ | {"TEST_USER_DIR": str(self.user),
                                "PATH": f"{self.bin}:/usr/bin:/bin"}
        # Redirect only the copied installer's home references; never change HOME.
        self.installer = self.repo / "install.sh"
        self.installer.write_text(self.installer.read_text().replace("$HOME", "$TEST_USER_DIR"))
        for cmd in ("sudo", "curl", "git", "chsh"):
            self.stub(cmd, 'echo "Unexpected external operation" >&2; exit 91')
        self.stub("pkill", "exit 0")
        self.stub("qtile", "exit 0")

    def stub(self, name, body):
        path = self.bin / name
        path.write_text("#!/bin/bash\n" + body + "\n")
        path.chmod(0o755)

    def run_install(self, *args):
        return subprocess.run(["bash", str(self.installer), *args], env=self.env,
                              text=True, capture_output=True)

    def test_offline_install_and_repeat_preserve_backups_and_session(self):
        (self.user / ".zshrc").write_text("original shell")
        (self.user / ".xinitrc").write_text("original session")
        for _ in range(2):
            result = self.run_install("--offline", "--vm")
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        self.assertEqual((self.user / ".xinitrc").read_text(), "original session")
        backups = list(self.user.glob(".zshrc.bak.*"))
        self.assertEqual(len(backups), 1)
        self.assertEqual(backups[0].read_text(), "original shell")
        self.assertTrue((self.user / ".config/qtile").is_symlink())
        self.assertTrue((self.user / ".local/bin/qtile-power-menu").exists())
        self.assertEqual((self.user / ".config/qtile-setup/session.env").read_text(),
                         "\nQTILE_COMPOSITOR=0\n")

    def test_new_session_and_selected_kitty_theme(self):
        theme = self.repo / "qtile/theme.py"
        theme.write_text(theme.read_text().replace('ACTIVE_THEME = "catppuccin_mocha"',
                                                  'ACTIVE_THEME = "nord"'))
        result = self.run_install("--offline")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((self.user / ".xinitrc").is_symlink())
        self.assertEqual((self.user / ".config/kitty/theme.conf").resolve().name, "nord.conf")

    def test_package_failure_stops_before_config_changes(self):
        result = self.run_install("--no-shell")
        self.assertEqual(result.returncode, 91)
        self.assertFalse((self.user / ".zshrc").exists())

    def test_optional_debian_shims_do_not_abort_arch_install(self):
        script = f'''source "{self.installer}"
command() {{
    case "$*" in
        '-v fdfind'|'-v batcat') return 1 ;;
        *) return 0 ;;
    esac
}}
install_extra_tools
echo continued
'''
        result = subprocess.run(["bash", "-c", script], env=self.env,
                                text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("continued", result.stdout)

    def test_full_arch_install_reaches_links_and_plugin_setup(self):
        self.stub("sudo", 'printf "%s\\n" "$@" >> "$TEST_USER_DIR/package-args"')
        self.stub("pacman", "exit 0")
        self.stub("starship", "exit 0")
        self.stub("zoxide", "exit 0")
        # Simulate downloaded OMZ installer and Git plugin clones.
        self.stub("curl", "printf '%s\\n' 'mkdir -p \"$TEST_USER_DIR/.oh-my-zsh\"'")
        self.stub("git", 'mkdir -p "${@: -1}"')
        result = self.run_install("--no-shell")
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        packages = (self.user / "package-args").read_text().splitlines()
        self.assertIn("-Syu", packages)
        self.assertIn("qtile", packages)
        self.assertNotIn("python-qtile", packages)
        self.assertNotIn("qtile-extras", packages)
        self.assertTrue((self.user / ".config/qtile/config.py").exists())
        self.assertTrue((self.user / ".oh-my-zsh/custom/plugins/zsh-autosuggestions").is_dir())

    def test_vm_flag_preserves_other_session_preferences(self):
        session = self.user / ".config/qtile-setup/session.env"
        session.parent.mkdir(parents=True)
        session.write_text("# local settings\nQTILE_COMPOSITOR=1\nCUSTOM_SETTING=yes\n")
        self.assertEqual(self.run_install("--offline", "--vm").returncode, 0)
        self.assertEqual(session.read_text(),
                         "# local settings\nQTILE_COMPOSITOR=0\nCUSTOM_SETTING=yes\n")

    def test_unknown_flag_fails_without_writes(self):
        result = self.run_install("--typo")
        self.assertEqual(result.returncode, 2)
        self.assertFalse((self.user / ".config").exists())

    def switch(self, theme):
        config = self.user / ".config"
        env = self.env | {"QTILE_DIR": str(config / "qtile"),
                          "KITTY_DIR": str(config / "kitty"),
                          "NVIM_DIR": str(config / "nvim"),
                          "STARSHIP_TOML": str(config / "starship.toml")}
        return subprocess.run(["bash", str(self.repo / "scripts/switch-theme.sh"), theme],
                              env=env, text=True, capture_output=True)

    def test_all_themes_preserve_source_links(self):
        self.assertEqual(self.run_install("--offline").returncode, 0)
        for theme in (self.repo / "qtile/themes").glob("*.py"):
            if theme.stem == "__init__":
                continue
            result = self.switch(theme.stem)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue((self.user / ".config/starship.toml").is_symlink())
            self.assertIn(f'palette = "{theme.stem}"',
                          (self.repo / "zsh/starship.toml").read_text())
            self.assertIn(f'ACTIVE_THEME = "{theme.stem}"',
                          (self.repo / "qtile/theme.py").read_text())
            self.assertIn(f'return "{theme.stem}"',
                          (self.repo / "nvim/lua/theme.lua").read_text())

    def test_invalid_theme_does_not_modify_files(self):
        self.assertEqual(self.run_install("--offline").returncode, 0)
        path = self.repo / "qtile/theme.py"
        before = path.read_bytes()
        for name in (".*", "../nord", "missing", "-n"):
            self.assertNotEqual(self.switch(name).returncode, 0)
        self.assertEqual(path.read_bytes(), before)

    def test_power_menu_cancel_never_invokes_session_commands(self):
        self.stub("rofi", "exit 1")
        self.stub("systemctl", "exit 91")
        self.stub("qtile", "exit 91")
        result = subprocess.run(["bash", str(self.repo / "scripts/power-menu.sh")], env=self.env)
        self.assertEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()
