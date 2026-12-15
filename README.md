# 谛听 DITING Desktop（桌面端）

谛听（DITING）是一个以本地 DNS 为核心的网络过滤与隐私工具。域名解析、规则匹配、缓存与日志都在设备本机完成，不依赖云端服务。

本仓库包含桌面端：Rust 特权服务负责系统 DNS 接管、局域网 DNS 服务与管理 API；管理界面由服务内嵌并托管的 React Web 管理页提供，支持 Windows 与 Linux（Debian）。Android 客户端位于独立仓库 [`haoze-evolluling/DITING`](https://github.com/haoze-evolluling/DITING)，平台共用内核位于 [`haoze-evolluling/DITING-Engine`](https://github.com/haoze-evolluling/DITING-Engine)。

## 主要能力

- 系统 DNS 接管：Windows 逐网卡接管，Linux 支持 systemd-resolved 等后端；提供紧急恢复与端口诊断。
- 局域网 DNS 服务：对外监听 53 端口，供路由器和终端共享解析与拦截。
- 客户端访问控制：限定可解析的局域网客户端，并按客户端限速。
- 加密 DNS 服务：以 DoT、DoH 向局域网提供加密解析，支持自签证书与 PEM/PKCS#12 导入。
- 上游解析、缓存、自定义重写、规则订阅、自定义规则、时间计划与应用拦截。
- 安全隐私：协议加固、ECS 隐私、DNS 重绑定与 hosts 防御。
- 查询日志与 CSV/JSON 导出、客户端分组流量统计与规则检测。
- 桌面管理端：React Web 管理页（由服务托管，浏览器访问），提供运行概览、DNS 启停、系统 DNS 接管、网络诊断、查询日志与 24 小时统计，并支持缓存策略与落盘、上游与 Bootstrap、域名条件分流与回退上游、规则订阅与服务拦截、时间计划、安全搜索与威胁情报、隐私加固与 Hosts/ECS/DNS64、域名重写与区文件、局域网访问控制与客户端分组、加密 DNS 与证书管理、登录页背景自定义、配置备份与恢复、Web 远程管理与管理员改密。
- 管理 API：HTTP/WebSocket，带认证与 CORS。
- 服务托管：Windows 通过 SCM 注册系统服务，Linux 提供 deb 安装包与服务注册命令。
- 开发者工具箱：DNS 调试诊断、代码规模扫描、桌面品牌图标导出、桌面版本号维护与 Windows/Linux 安装包构建流水线。

## 技术架构

### 仓库布局

| 目录 | 内容 |
| --- | --- |
| `service/` | 桌面服务构建与打包资产、版本真源 `VERSION` 与 Linux 打包脚本 |
| `ui/` | React Web 管理端；Vite 构建产物由服务嵌入并托管为 Web 管理页 |
| `toolbox/` | Python 开发者工具箱（DNS 调试、代码扫描、Logo 工作室、桌面版本维护）与安装包构建引擎 |
| `rust/` | Rust 工作区：桌面服务 crate 位于 `rust/crates/desktop/`；平台共用内核通过 Git 依赖引用独立仓库 `DITING-Engine` |
| `docs/development/desktop-ui.md` | 桌面管理端架构、设计约定与开发说明 |
| `build_exe.bat`、`build_deb.bat` | Windows EXE 与 Linux deb 安装包交互式构建入口 |

### 桌面端运行时

`diting-service` 是纯 Rust 特权服务，负责：

- 启动与管理 DNS 监听（UDP、TCP，以及 DoT、DoH 加密服务）。
- 接管系统 DNS、配置防火墙、诊断端口占用，并在退出或异常时恢复原配置。
- 提供 HTTP/WebSocket 管理 API，默认监听 `127.0.0.1:15353`，包含认证与 CORS。

服务同时托管内嵌的 Web 管理页：`rust/crates/desktop/diting-desktop-ipc/build.rs` 在编译期读取
`ui/dist`，未构建前端时返回占位页。管理页通过回环地址访问同一套管理 API，
安装包会在公共桌面创建“谛听 DNS 管理页”快捷方式。

桌面端数据目录：

- Windows：`%ProgramData%\DITING`
- Linux root：`/etc/diting` 与 `/var/lib/diting`
- Linux 非 root：`~/.diting`
- 可用环境变量 `DITING_DATA_DIR` 覆盖

配置、规则正文、DNS 缓存、查询日志、接管状态与管理端会话统一保存在数据目录下的
`diting.db`（SQLite，WAL 模式）。证书 PEM/私钥、登录背景图与 `service.log` 仍保留为文件。
首次启动会把旧的 `config.json`、`filters/`、`querylog/`、`cache.json`、`dns_state.json`
导入数据库，成功后删除旧文件；导入失败时保留旧文件并在本次运行回退文件后端。

### Rust 工作区

Rust 工作区只包含桌面专用 crate，目录位于 `rust/crates/desktop/`；平台共用内核通过 Cargo Git 依赖引用 [`haoze-evolluling/DITING-Engine`](https://github.com/haoze-evolluling/DITING-Engine)：

| 分组 | 目录 | 主要 crate | 职责 |
| --- | --- | --- | --- |
| 平台共用 | `haoze-evolluling/DITING-Engine` | `diting-engine-core`、`diting-dns-wire`、`diting-dns-core`、`diting-dns-cache-core`、`diting-resolver-core`、`diting-upstream-core`、`diting-policy-core`、`diting-config-core`、`diting-bootstrap-core`、`diting-services-core`、`diting-go-compat` 等 | 解析、缓存、上游传输、策略、配置文档、日志与统计 |
| 桌面专用 | `rust/crates/desktop/` | `diting-desktop-api`、`diting-desktop-core`、`diting-desktop-dns`、`diting-desktop-platform`、`diting-desktop-app`、`diting-desktop-ipc`、`diting-desktop-sqlite`、`diting-desktop-service`、`diting-filter-core`、`diting-rewrite-core`、`diting-stamp-core` | 配置模型、桌面 DNS 数据面、平台能力、运行时、SQLite 存储、管理 API 与服务二进制 |

## 环境要求

| 组件 | 要求 |
| --- | --- |
| Rust | 稳定版工具链与 Cargo，edition 2021 |
| Node.js | 20 或更高，用于桌面管理端 Web 界面构建 |
| Python | 3.10 或更高，用于工具箱、构建与验证脚本；工具箱界面需要 `toolbox/requirements.txt` 中的依赖 |
| Windows 打包 | Visual Studio 的“使用 C++ 的桌面开发”工作负载（提供 Rust MSVC 链接器）；生成 EXE 安装包使用 Inno Setup 7（缺失时构建脚本自动下载到 `.tools`） |
| Linux 打包 | Cargo；在 Windows 上生成 deb 需要 WSL |

## 构建与运行

### 桌面服务

启动 Rust 服务：

```bash
cd rust
cargo run -p diting-desktop-service -- -run
```

服务默认在 `127.0.0.1:15353` 提供管理 API 与 Web 管理页。系统 DNS 接管等特权操作需要管理员
或 root 权限。

生成安装包：

```bat
build_exe.bat
build_deb.bat
```

第一条命令生成 Windows EXE 安装包，第二条生成 Linux deb（经 WSL）。完整流水线为：`ui` 前端构建 → `diting-service` 编译（嵌入 Web 管理页）→ Inno Setup / deb 安装包；版本号取自 `service/VERSION`，产物位于 `service\build\bin`。构建前端需要 Node.js 与 npm，可用 `--skip-ui` 跳过并生成不带 Web 管理页的服务安装包。Windows 安装完成后会在公共桌面创建“谛听 DNS 管理页”快捷方式，用默认浏览器打开 Web 管理页。

Linux 单独构建：

```bash
cd service
./build_linux.sh --package
```

`diting-service` 还提供 `-check-ports`、`-restore`、`-reset-password`、`-service install|uninstall`、`-config`、`-port`、`-ipc-addr` 与 `-token` 等参数。

### 桌面管理端

管理端位于 `ui/`，使用 Vite + React 19 + TypeScript，构建产物由服务嵌入为 Web
管理页，通过浏览器访问 `http://127.0.0.1:15353/`。

```bash
cd ui
npm install
npm run dev            # 浏览器开发模式，/api 代理到 127.0.0.1:15353
npm run build          # 类型检查并构建前端到 ui/dist
```

需要连接其他端口的探测服务时，可设置 `DITING_DEV_API`，例如
`DITING_DEV_API=http://127.0.0.1:15355 npm run dev`。前端的 `npm run build` 必须在
`cargo build -p diting-desktop-service` 之前执行，服务才会嵌入最新的 Web 管理页。

### 开发者工具箱

桌面端工具箱位于 `toolbox/`，只包含桌面专属能力；Android 的版本号与图标脚本位于 Android 仓库的 `android/toolbox/`。

```bash
pip install -r toolbox/requirements.txt
python toolbox/app.py                                        # 启动交互式工具箱
python -m toolbox.core.version_manager --show                # 查看版本号真源与派生位置
python -m toolbox.core.version_manager 2.9.3                 # 同步 service/VERSION 与 UI 镜像
python -m toolbox.core.logo_generator                        # 导出桌面服务图标（PNG / ICO）
python -m toolbox.core.dns_engine --help                     # DNS 调试与批量压测
```

### Rust 验证

在 `rust/` 目录执行基础检查：

```bash
cargo fmt --all --check
cargo clippy --all-targets -- -D warnings
cargo test
```

或使用统一验证脚本：

```bash
python rust/verify.py
```

管理端执行 `cd ui && npm run build` 进行类型检查与生产构建。前端开发说明见
`docs/development/desktop-ui.md`。

## 数据与隐私

- 解析、规则匹配、缓存与查询日志默认全部在本机完成，不要求登录账号或上传数据。
- 桌面端的配置、规则、缓存、查询日志与会话保存在数据目录的 `diting.db` 中，证书与登录背景图保留为文件；可通过 `DITING_DATA_DIR` 迁移整个数据目录。
- 应用更新与规则订阅等网络访问仅使用用户配置的服务地址。

## 参与与反馈

项目仓库：<https://github.com/haoze-evolluling/DITING-Desktop>

问题反馈与功能建议请提交 Issue；代码贡献请提交 Pull Request，并遵循 `AGENTS.md` 中的代码规范与提交约定。

## 许可

本项目以 GNU General Public License v3.0 授权，完整条款见 `LICENSE`。
