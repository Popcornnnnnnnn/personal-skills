"""Unit tests for social-publish/scripts/check_campaign.py."""
from __future__ import annotations

import importlib.util
from pathlib import Path
import tempfile
import unittest

SCRIPT_PATH = Path(__file__).resolve().parent.parent / "scripts" / "check_campaign.py"
SPEC = importlib.util.spec_from_file_location("check_campaign", SCRIPT_PATH)
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)

VALID_LINUX_DO_POST = """# LINUX DO Draft

- **Route**: #开源推广
- **Category**: 开发调优
- **Tags**: 软件开发, 开源推广
- **Repo backlink verified**: Yes — README links to https://linux.do/

---

#### 本帖使用社区开源推广，符合推广要求。我申明并遵循社区要求的以下内容：
* **我的帖子已经打上 #开源推广 标签：** 是
* **我的开源项目完整开源，无未开源部分：** 是
* **我的开源项目已链接认可 LINUX DO 社区：** 是
* **我帖子内的项目介绍，AI生成、润色内容部分已截图发出：** 是
* **以上选择我承诺是永久有效的，接受社区和佬友监督：** 是

*以下为项目介绍正文内容，AI生成、润色内容已使用截图方式发出*

---

开源一个小工具，欢迎反馈。
"""

VALID_XHS_POST = """# Metadata

- **Pillar**: indie-build
- **Carrier**: carousel
- **Publish channel**: creator.xiaohongshu.com (14-day schedule)
- **AIGC disclosure**: Not required — real UI screenshots
- **Shutiao eligible**: No — names an indie tool
- **Suggested schedule**: Tue 19:40 Asia/Shanghai
- **Conversion path**: Searchable name `Port Tools` on screen

## Title

Mac端口占用一键清理小工具

## Body

每次写代码最烦的就是端口又被占了，查进程杀进程要敲好几条命令。

我随手做了一个本地菜单栏小工具，一眼看到哪个服务占着端口，点一下就能停掉。

#Mac工具 #效率工具 #独立开发

## Assets

- 01-cover.png
"""

VALID_XHS_CHECKLIST = """- [x] Zero external URLs
- [x] Verified AI disclosure action
"""


class CheckCampaignTests(unittest.TestCase):
    def test_valid_linux_do_open_source_package_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            pkg = Path(tmp) / "linux-do"
            pkg.mkdir()
            (pkg / "POST.md").write_text(VALID_LINUX_DO_POST, encoding="utf-8")
            (pkg / "CHECKLIST.md").write_text("- [x] Verified backlink\n", encoding="utf-8")

            res = MOD.check_linux_do(pkg)
            self.assertTrue(res["ok"], res)
            self.assertEqual(res["errors"], [])
            self.assertEqual(res["metrics"]["declaration_items_valid"], 5)
            self.assertEqual(res["metrics"]["tags"], ["软件开发", "开源推广"])

    def test_linux_do_rejects_tag_order_checkboxes_and_non_yes_answers(self):
        with tempfile.TemporaryDirectory() as tmp:
            # 1. Missing primary tag before 开源推广
            pkg1 = Path(tmp) / "bad-order"
            pkg1.mkdir()
            bad_order = VALID_LINUX_DO_POST.replace("软件开发, 开源推广", "开源推广, 软件开发")
            (pkg1 / "POST.md").write_text(bad_order, encoding="utf-8")
            res1 = MOD.check_linux_do(pkg1)
            self.assertFalse(res1["ok"])
            self.assertTrue(any("precede '开源推广'" in e for e in res1["errors"]), res1["errors"])

            # 2. Markdown checkbox instead of 是 format + missing item + 否 answer
            pkg2 = Path(tmp) / "bad-decl"
            pkg2.mkdir()
            bad_decl = (
                VALID_LINUX_DO_POST.replace(
                    "* **我的帖子已经打上 #开源推广 标签：** 是",
                    "- [x] **我的帖子已经打上 #开源推广 标签：** 是",
                )
                .replace(
                    "* **我的开源项目完整开源，无未开源部分：** 是",
                    "* **我的开源项目完整开源，无未开源部分：** 否",
                )
                .replace(
                    "* **以上选择我承诺是永久有效的，接受社区和佬友监督：** 是",
                    "",
                )
            )
            (pkg2 / "POST.md").write_text(bad_decl, encoding="utf-8")
            res2 = MOD.check_linux_do(pkg2)
            self.assertFalse(res2["ok"])
            joined = "\n".join(res2["errors"])
            self.assertIn("markdown checkbox", joined)
            self.assertIn("must be answered '是'", joined)
            self.assertIn("Missing required 开源推广 declaration item", joined)

            # 3. Missing backlink verification
            pkg3 = Path(tmp) / "no-backlink"
            pkg3.mkdir()
            no_backlink = VALID_LINUX_DO_POST.replace(
                "Yes — README links to https://linux.do/", "pending"
            )
            (pkg3 / "POST.md").write_text(no_backlink, encoding="utf-8")
            res3 = MOD.check_linux_do(pkg3)
            self.assertFalse(res3["ok"])
            self.assertTrue(any("Repo backlink verified" in e for e in res3["errors"]))

    def test_campaign_delegates_linux_do_and_xiaohongshu_together(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ld = root / "linux-do"
            ld.mkdir()
            (ld / "POST.md").write_text(VALID_LINUX_DO_POST, encoding="utf-8")
            (ld / "CHECKLIST.md").write_text("- [x] OK\n", encoding="utf-8")

            xhs = root / "xiaohongshu" / "note-1"
            xhs.mkdir(parents=True)
            (xhs / "POST.md").write_text(VALID_XHS_POST, encoding="utf-8")
            (xhs / "CHECKLIST.md").write_text(VALID_XHS_CHECKLIST, encoding="utf-8")

            # Valid campaign passes in copy-only mode
            ok_report = MOD.check_campaign(root, copy_only=True)
            self.assertTrue(ok_report["ok"], ok_report)
            self.assertEqual(ok_report["checked_count"], 2)
            self.assertEqual([r["channel"] for r in ok_report["results"]], ["linux-do", "xiaohongshu"])

            # RedNote URL leak in Body fails delegated check and fails overall campaign
            (xhs / "POST.md").write_text(
                VALID_XHS_POST.replace(
                    "#Mac工具 #效率工具 #独立开发",
                    "源码地址 https://github.com/example/demo\n\n#Mac工具 #效率工具 #独立开发",
                ),
                encoding="utf-8",
            )
            fail_report = MOD.check_campaign(root, copy_only=True)
            self.assertFalse(fail_report["ok"])
            self.assertTrue(any("[xiaohongshu:note-1]" in e for e in fail_report["errors"]), fail_report["errors"])

    def test_cli_exit_codes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            # Empty dir -> exit 2
            self.assertEqual(MOD.main([str(root), "--json"]), 2)

            ld = root / "linux-do"
            ld.mkdir()
            (ld / "POST.md").write_text(VALID_LINUX_DO_POST, encoding="utf-8")
            (ld / "CHECKLIST.md").write_text("- [x] OK\n", encoding="utf-8")
            self.assertEqual(MOD.main([str(root), "--json"]), 0)


if __name__ == "__main__":
    unittest.main()
