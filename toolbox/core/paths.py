#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""谛听 (DITING) 桌面端项目路径单一真源。

工具箱的每个模块都从仓库根推导路径。桌面端仓库采用扁平结构
（`service/`、`ui/`、`toolbox/`、`rust/`），不再依赖 Android 仓库目录。
"""

import os
from typing import Optional

_CORE_DIR = os.path.dirname(os.path.abspath(__file__))
TOOLBOX_DIR = os.path.dirname(_CORE_DIR)
ROOT_DIR = os.path.dirname(TOOLBOX_DIR)

SERVICE_DIR = os.path.join(ROOT_DIR, "service")
DESKTOP_VERSION_FILE = os.path.join(SERVICE_DIR, "VERSION")
DESKTOP_UI_DIR = os.path.join(ROOT_DIR, "ui")
DESKTOP_UI_PACKAGE_JSON = os.path.join(DESKTOP_UI_DIR, "package.json")
DESKTOP_UI_PACKAGE_LOCK = os.path.join(DESKTOP_UI_DIR, "package-lock.json")

WEB_DIR = os.path.join(TOOLBOX_DIR, "web")
BRAND_DIR = os.path.join(TOOLBOX_DIR, "assets", "brand")
BRAND_XML = os.path.join(BRAND_DIR, "ic_splash_squircle_logo.xml")

BUILD_BIN_DIR = os.path.join(SERVICE_DIR, "build", "bin")
INSTALLER_DIR = os.path.join(SERVICE_DIR, "build", "windows", "installer")
TOOLS_DIR = os.path.join(ROOT_DIR, ".tools")
INNO_SETUP_DIR = os.path.join(TOOLS_DIR, "InnoSetup7")


def resolve(path: Optional[str]) -> str:
    """把用户输入解析为绝对路径；相对路径一律以仓库根为基准。"""
    if not path:
        return ROOT_DIR
    expanded = os.path.expanduser(str(path).strip())
    if not os.path.isabs(expanded):
        expanded = os.path.join(ROOT_DIR, expanded)
    return os.path.abspath(expanded)


def relative(path: str) -> str:
    """返回相对仓库根、使用正斜杠的展示路径。"""
    return os.path.relpath(os.path.abspath(path), ROOT_DIR).replace("\\", "/")
