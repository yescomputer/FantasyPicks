# FantasyPicks

FantasyPicks 是一个 AltStore 第三方精选索引源，用来索引一些好用的 iOS 侧载应用。

源地址：

```text
https://yescomputer.github.io/FantasyPicks/source.json
```

项目仓库：<https://github.com/yescomputer/FantasyPicks>

## 收录应用

当前收录 106 个应用，IPA 直接链接到原作者 GitHub Releases 或官方软件源。

| 方向 | 应用 |
| --- | --- |
| 阅读 | Aidoku、Venera、VeneraNext、Anx Reader、Breeze、小浣熊阅读、Fushi、ReadAware、EhPanda、Pikapika、Jasmine、Haka Comic、Absorb |
| 影音 | PiliPlus、LiLite、Simple Live、NipaPlay-Reload、Kazumi、oneAnime、Animeko、AnimeFlow、Spotube、MeloX、Metrolist、Mornye、Kumone、Streamyfin、Cinetry、DouDuo、Opaline、ApexDrama、Nuvio |
| AI | Kelivo、Off Grid AI、Conduit、Poki、Luker、OpenCode Mobile |
| 社区 | FluxDO、v2Explore、Bangumi、知乎--、TiebaPure、虎扑X、Voyager、Hackers |
| 工具 | Feather、Ksign、SayoSign、Reynard Browser、iTorrent、qBitControl、Gopeed、FluxDown、LiveContainer、StikDebug、Swipt、SideStore、AltStore、Clip、IPA Decrypt、Swipterm、LinuxRunner、LinPad、ServerBox、Code App、Tamio、Open Screen Sharing、Airhand、OpenParsec、Nyxian、MiniWatts、OldOS、Saber、文析助手、BeeCount、GestaltX、WQ Files、AirBeep、Gester、iPadn |
| 模拟器与游戏 | PPSSPP、Delta、Manic EMU、Provenance、DolphiniOS (Public Beta)、iCube、iFly、Flycast、SameBoy、ARMSX2 iOS、AetherPS4、Utsuro、Podium、Fathom、Madeira、UTM、UTM SE、Andarium、Husk、Henge、S2Arm、PokeMMO、osu!lazer、VCMI、Flappy Bird |

完整上游与资产匹配规则见 [apps.json](apps.json)，具体版本和最低系统要求见 [source.json](source.json)。

## 使用说明

- NipaPlay-Reload、Streamyfin、Cinetry、Absorb 需要用户自己的本地或自建媒体服务；qBitControl、Conduit、OpenCode Mobile 需要已部署的对应后端；Kelivo、ReadAware、Luker 需要配置模型服务；Off Grid AI 需在设备端下载本地模型。
- EhPanda、Pikapika、Jasmine、Haka Comic 涉及成人向内容（NSFW）或特定社区源，请按需安装并自行处理账号与网络环境。
- iTorrent 普通侧载使用上游支持的 AltStore 或 SideStore。
- LiveContainer 收录独立版，请先阅读[官方安装说明](https://livecontainer.github.io/docs/installation)并完成证书配置；StikDebug 需要配对文件、回环 VPN 和满足调试条件的目标应用。
- SideStore 首次安装与配置需结合电脑端工具、配对文件及本地回环 VPN；SayoSign 使用 Apple ID 签名与本机安装需开启开发者模式并完成配对；AltStore、Clip、Delta 索引官方软件源（[altstore.io](https://altstore.io)）稳定版，AltStore 首次安装或部分版本更新仍需通过电脑端 AltServer 完成。
- Swipt 需要开启开发者模式并按[官方文档](https://swipt.io)完成本机配对；由于上游暂未发布正式版，当前跟踪 Nightly 预发布包。
- IPA Decrypt 的 iOS 版解密需要自行导入匹配的 16 字节 FairPlay 凭据（Mac 本机模型格式不可直接导入 iOS），TestFlight 下载依赖非公开协议，受 Apple 服务调整影响。
- Swipterm、LinuxRunner、LinPad 均支持在非越狱设备运行 Linux 环境，其中 LinPad（约 608 MB）面向 iPad 窗口化桌面；侧载版可分别配合 Swipt、内置配对 JIT 或 StikDebug 启用原生 ARM64 JIT。
- Nyxian 需 iOS 18+ 并按上游说明配置证书；Poki 需 iOS 18+；DouDuo、Hackers 需 iOS 26.0+；FluxDown 需 iOS 26.1+；虎扑X 需 iOS 26.5+；EhPanda 当前版本需 iOS 27.0+；GestaltX 的本机 MobileGestalt 访问需 iOS / iPadOS 27.x（iOS 26.x 仅支持本地 plist 编辑），重签时主应用与分享扩展需保留共同的 App Group。
- [WQ Files](https://github.com/kolbicz/WQFiles) 收录普通侧载版，需 iOS 15+。可访问的目录随系统版本和签名权限变化，清理前请先备份重要数据。
- [AirBeep](https://github.com/LinkPass888/AirBeep) 需 iOS 26+，并需在「文件」中启用 iCloud 云盘。静音可能使通话对方无法获知录音，请事先告知并取得必要同意。
- [Gester](https://github.com/sasobhabha/Gester) 的安装包标注最低 iOS 14.0，作者仅声明支持 iOS 27.0.1 至 27.2。iOS 27.2 上默认方式需要 App Group，修改设备配置前请先备份。
- [iPadn](https://github.com/mengangs/ipadn) 收录含实时活动扩展的标准版，需 iOS 16+。公开发行版已归档在 2.3.5，后续版本不会通过本源更新。
- PPSSPP、Manic EMU（SideloadJIT 版）、iCube、iFly、Husk 的 JIT 为可选或进阶加速能力；UTM 标准版、DolphiniOS (Public Beta)、Henge、ARMSX2 iOS、Flycast、Madeira、AetherPS4、Utsuro、Fathom 及 Podium（iOS 17.4+）需要或建议配合 JIT（如 StikDebug）运行；UTM SE 无需 JIT，但解释执行性能有限；S2Arm、Fathom 需要 iOS 18+；Provenance（约 1.0 GB）、Madeira（约 426 MB，官方要求 iOS 26+）、Code App（约 370 MB）安装包体积较大；Utsuro 处于早期 Alpha 阶段（iOS 构建尚未完成全面真机测试）；Nuvio 不内置任何片源，需自行配置插件或媒体来源；游戏文件、BIOS、固件、ROM（含 PokeMMO 所需原版 ROM）、原版数据与系统镜像均由用户自行准备。
- Andarium 来自 `imxieyi/Kernarium`，需要 iOS 26 或更高版本（安装包约 1.2 GB）；免费 Apple ID 侧载建议保留 Increased Memory Limit 权限（AltStore 2.2+ 支持），JIT 为可选能力并可通过 StikDebug 启用。
- 本源直接引用上游 IPA，默认不收录依赖 `NetworkExtension`（免费 Apple ID 无法签署）的 VPN/代理类客户端及巨魔/越狱独占工具；安装后的扩展和系统能力取决于设备、系统版本及签名方式。

GitHub Actions 每日检查上游发行并更新软件源，也可以手动运行 `Update AltStore Source`。新增条目的版本与权限已按官方发行包核对，后续权限变化需同步维护。
