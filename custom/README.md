# 创幻云客户端分发配置

本目录集中管理创幻云版 RustDesk 客户端的安装脚本与服务器连接配置。

## 文件说明

| 文件 | 用途 |
|---|---|
| `client-config.json` | **唯一需要修改的源文件**，明文保存服务器地址、key、API 地址 |
| `gen_config.py` | 配置串生成工具：读取上面的 JSON，生成 `--config` 加密串并写回两个安装脚本 |
| `linuxclientinstall.sh` | Linux 一键安装脚本（从服务器 `/opt/gohttp/public/` 同步） |
| `WindowsAgentAIOInstall.ps1` | Windows 一键安装脚本（从服务器 `/opt/gohttp/public/` 同步） |

## 换服务器 IP 的操作步骤

只需三步：

1. 修改 `client-config.json` 中的 `host`、`relay`、`api` 为新服务器地址。
   如果 key 也更换，同时改 `key`。
2. 运行生成工具：

   ```bash
   python3 gen_config.py
   ```

   它会自动把新串写回两个安装脚本里的 `rustdesk_cfg` 变量。
3. 校验无误后，把更新后的两个脚本上传到分发服务器的
   `/opt/gohttp/public/` 目录（gohttpserver 8000 端口）。

可用 `python3 gen_config.py --check` 只校验、不写文件：若脚本里的串与
JSON 不一致会以非零状态退出，可用于 CI 检查。

## 配置串算法说明

`rustdesk_cfg` 是 RustDesk 的混淆串，算法与
`src/custom_server.rs::get_custom_server_from_string` 对应：

```
明文 JSON（字段顺序 host, relay, key, api）
  -> Base64URL 编码
  -> 字符串整体反转
  -> 去掉开头的 '=' padding
```

反向解码时补回 padding、反转、Base64URL 解码即可还原明文。
字段顺序影响生成的串，请勿调整 `client-config.json` 的键顺序。

## 当前配置（未改动，待确认新 IP 后更新）

```
host : 206.237.8.157
relay: 206.237.8.157
key  : YqFcrU2cTFNgY6fBKoYfrljxqZ89PvG7cZ6SucMeN9A=
api  : https://206.237.8.157
```

> 注意：源码 `libs/hbb_common/src/config.rs` 中的硬编码默认值
> `RENDEZVOUS_SERVERS` 与 `RS_PUB_KEY` 与此处一致。换 IP 时除了改本目录配置，
> 还需同步修改那两个常量后重新编译，两者缺一不可。
