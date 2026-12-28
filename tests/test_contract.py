"""Contract tests for qbittorrent-adapter (cloud.lazycat.app.qbittorrent)."""

from pathlib import Path
import unittest

import yaml

ROOT = Path(__file__).resolve().parents[1]


class AdapterContractTest(unittest.TestCase):
    def test_required_files_exist(self) -> None:
        required = ['package.yml', 'lzc-manifest.yml', 'lzc-build.yml', 'lazycat-action.yml', 'icon.png', 'lzc-deploy-params.yml', 'content/sh/login.js', 'content/sh/init.sh', 'content/qbConfig/qBittorrent.conf']
        for rel in required:
            self.assertTrue((ROOT / rel).is_file(), f"missing {rel}")

    def test_init_scripts_are_executable(self) -> None:
        for rel in ('content/sh/init.sh', 'content/sh/migration_data.sh'):
            mode = (ROOT / rel).stat().st_mode
            self.assertTrue(mode & 0o111, f"{rel} must be executable (mode={oct(mode)})")

    def test_package_and_action_config(self) -> None:
        pkg = yaml.safe_load((ROOT / "package.yml").read_text(encoding="utf-8"))
        self.assertEqual(pkg.get("package"), 'cloud.lazycat.app.qbittorrent')
        self.assertTrue(pkg.get("version"))

        cfg = yaml.safe_load((ROOT / "lazycat-action.yml").read_text(encoding="utf-8"))
        self.assertEqual(cfg.get("version"), 2)
        self.assertEqual(cfg["build"]["compat_check"], "strict")
        self.assertEqual(cfg["images"][0]["service"], 'bt')
        self.assertEqual(cfg["images"][0]["delivery"]["mode"], "lazycat")
        self.assertFalse(cfg["stores"]["official"]["create_if_missing"])

    def test_manifest_upgrade_compatibility(self) -> None:
        cfg = yaml.safe_load((ROOT / "lazycat-action.yml").read_text(encoding="utf-8"))
        mf = yaml.safe_load((ROOT / "lzc-manifest.yml").read_text(encoding="utf-8"))
        app = mf.get("application", {})
        self.assertEqual(app.get("subdomain"), 'qbittorrent')
        self.assertEqual(bool(app.get("multi_instance", False)), True)
        svc = mf.get("services", {}).get('bt')
        self.assertIsNotNone(svc, "expected service bt")
        self.assertEqual(svc.get("binds") or [], ['/lzcapp/var/log:/config/qBittorrent/logs', '/lzcapp/var/config:/config/qBittorrent/', '/lzcapp/run/mnt/home/下载:/config/Downloads', '/lzcapp/pkg/content/sh:/custom-cont-init.d'])
        self.assertEqual(svc.get("network_mode"), "host")
        self.assertTrue(len(app.get("injects") or []) >= 1)
        self.assertTrue(mf.get("ext_config", {}).get("enable_document_access") is True)
        self.assertEqual(cfg["source"]["select"].get("major_offset"), 1)


if __name__ == "__main__":
    unittest.main()
