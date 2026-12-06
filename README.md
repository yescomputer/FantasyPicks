# FantasyPicks

FantasyPicks 是一个 AltStore 第三方精选索引源，用来索引一些好用的 iOS 侧载应用。

源地址：

```text
https://yescomputer.github.io/FantasyPicks/source.json
```

项目仓库：<https://github.com/yescomputer/FantasyPicks>

## 收录应用

当前收录 28 个应用，IPA 直接链接到原作者 GitHub Releases 或官方软件源。

| 方向 | 应用 |
| --- | --- |
| 阅读 | Aidoku、Venera、Mangayomi、Anx Reader |
| 影音 | PiliPlus、Simple Live、NipaPlay-Reload、Kazumi、Spotube、MeloX |
| AI | Kelivo |
| 社区 | FluxDO、v2Explore |
| 工具 | Feather、Reynard Browser、iTorrent、qBitControl、LiveContainer、StikDebug、Swipt、SideStore、SayoSign、AltStore、IPA Decrypt、Swipterm |
| 模拟器 | PPSSPP、UTM SE、Andarium |

完整上游与资产匹配规则见 [apps.json](apps.json)，具体版本和最低系统要求见 [source.json](source.json)。

## 使用说明

- NipaPlay-Reload 需要用户自己的本地或 NAS 媒体资源；qBitControl 需要已部署的 qBittorrent 服务；Kelivo 需要配置相应模型服务。
- iTorrent 普通侧载使用上游支持的 AltStore 或 SideStore。
- LiveContainer 收录独立版，请先阅读[官方安装说明](https://livecontainer.github.io/docs/installation)并完成证书配置；StikDebug 需要配对文件、回环 VPN 和满足调试条件的目标应用。
- SideStore 首次安装与配置需结合电脑端工具、配对文件及本地回环 VPN；SayoSign 使用 Apple ID 签名与本机安装需开启开发者模式并完成配对；AltStore 索引官方软件源（[altstore.io](https://altstore.io)）稳定版，首次安装或部分版本更新仍需通过电脑端 AltServer 完成。
- Swipt 需要开启开发者模式并按[官方文档](https://swipt.io)完成本机配对；由于上游暂未发布正式版，当前跟踪 Nightly 预发布包。
- IPA Decrypt 的 iOS 版解密需要自行导入匹配的 16 字节 FairPlay 凭据（Mac 本机模型格式不可直接导入 iOS），TestFlight 下载依赖非公开协议，受 Apple 服务调整影响。
- Swipterm 无需 JIT 即可运行 Linux 环境，侧载版可配合 Swipt 自动启用原生 ARM64 JIT；收录上游稳定版 `Swipterm.ipa`。
- PPSSPP 的 JIT 为可选能力；UTM SE 无需 JIT，但解释执行性能有限。游戏文件和系统镜像由用户自行准备。
- Andarium 来自 `imxieyi/Kernarium`，需要 iOS 26 或更高版本（安装包约 1.2 GB）；免费 Apple ID 侧载建议保留 Increased Memory Limit 权限（AltStore 2.2+ 支持），JIT 为可选能力并可通过 StikDebug 启用。
- 本源直接引用上游 IPA；安装后的扩展和系统能力取决于设备、系统版本及签名方式。

GitHub Actions 每日检查上游发行并更新软件源，也可以手动运行 `Update AltStore Source`。新增条目的版本与权限已按官方发行包核对，后续权限变化需同步维护。
