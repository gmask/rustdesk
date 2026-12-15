#!/usr/bin/env python3
"""
RustDesk 客户端配置串生成工具。

用法：
    python3 gen_config.py            # 读 client-config.json，输出加密串并写回两个安装脚本
    python3 gen_config.py --check     # 只校验，不写文件

算法（对应 rustdesk/rustdesk/src/custom_server.rs::get_custom_server_from_string）：
    明文 JSON  ->  Base64URL  ->  字符串反转  ->  去掉开头的 '=' padding

换服务器 IP 时只需修改 client-config.json，然后运行本脚本，
两个安装脚本里内嵌的 rustdesk_cfg 会自动更新。
"""
import base64
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CONFIG = HERE / "client-config.json"
SCRIPTS = [
    HERE / "linuxclientinstall.sh",
    HERE / "WindowsAgentAIOInstall.ps1",
]
KEY_ORDER = ["host", "relay", "key", "api"]


def dump_config(cfg: dict) -> str:
    # RustDesk 序列化顺序固定为 host, relay, key, api，字段顺序影响生成的串
    obj = {k: cfg[k] for k in KEY_ORDER}
    raw = json.dumps(obj, separators=(",", ":"), ensure_ascii=False)
    encoded = base64.urlsafe_b64encode(raw.encode("utf-8")).decode("ascii")
    return encoded[::-1].lstrip("=")


def load_config() -> dict:
    cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
    missing = [k for k in KEY_ORDER if k not in cfg]
    if missing:
        raise SystemExit(f"client-config.json 缺少字段: {missing}")
    return cfg


def main() -> None:
    check_only = "--check" in sys.argv
    cfg = load_config()
    new_str = dump_config(cfg)
    print(f"配置串长度: {len(new_str)}")
    print(f"配置串: {new_str}")

    for path in SCRIPTS:
        text = path.read_text(encoding="utf-8")
        # 匹配 rustdesk_cfg="..." （bash 与 PowerShell 都适用）
        pattern = r'(rustdesk_cfg\s*=\s*)"[^"]*"'
        updated, count = re.subn(pattern, lambda m: m.group(1) + '"' + new_str + '"', text)
        if count != 1:
            raise SystemExit(f"{path.name}: 期望找到 1 处 rustdesk_cfg，实际找到 {count} 处")
        if updated == text:
            print(f"{path.name}: 无需变更")
        elif check_only:
            print(f"{path.name}: [check] 需要更新")
            sys.exit(1)
        else:
            path.write_text(updated, encoding="utf-8")
            print(f"{path.name}: 已更新")


if __name__ == "__main__":
    main()
