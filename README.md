<div align="center">

<img src="assets/icons/hicolor/scalable/apps/cowtype.svg" width="96" alt="CowType 图标">

# CowType

CowType(牛子输入法) 是基于 Fcitx5 的自由多功能 Linux 拼音输入法，面向所有需求的用户。

支持拼音、双拼、五笔、码表、语音输入。

基本输入离线处理，互译仅在主动翻译时将文本发送到所选服务。

[常见问题](./QUESTIONS.md)

</div>

如果您是以下类型用户，都可以优先考虑 CowType：
- 普通桌面用户
- 需要自定义脚本以提升体验的用户
- 使用龙芯设备的用户
- 进行政务、编辑、出版等涉及生僻字工作的用户
- 使用较低性能设备的用户
- 较常使用语音输入的用户
- 有较多外语交流需求的用户

## 中文支持

基于 libime 并支持以下特性：

1. 支持全拼简拼和拼音预测
2. 支持 8 种双拼方案
3. 支持五笔 86 输入
4. 支持超长句输入和行内修改、部分上屏
5. 支持邻键纠错(如v<->b, i<->u等)、顺序纠错(缺失、重复等)
6. 支持动态学习高频词语并优先展示
7. 可选的基于 OpenCC 的繁体输入支持
8. 基于全量 Unicode CLDR 的表情和符号关键词匹配
9. 更顺手的句子-长词组-词组-单字排列方式
10. 通过可选统计模型提高长句预测准确性
11. 支持中英文间自动加空格

拼音默认使用雾凇词库；需要更多词汇时，可在设置里下载万象词库。
系统 Fcitx/libime 词库在“词库”页手动启用，默认关闭。
支持词库预编译缓存，详见[词库说明](docs/DICTIONARIES.md)。五笔使用五笔词库。

本地统计语言模型默认关闭。开启后长句准确率可达 90%/50词 以上。
> 准确率受语句复杂度等多因素影响，实际使用时可能无法达到预期效果。

双拼支持方案：自然码、微软、紫光、智能 ABC 、中文之星、拼音加加、小鹤、国标。

大样本测试中，开启模型后性能、匹配正确率接近 WowType ，关闭后正确率下降约 3% 但选词性能提升了 100% ~ 500% 。
> 性能实际差异在当前时代的计算机上可能不明显，在测试机中最大计算时长也只有 20ms 。
> 若无明确性能要求，仍建议开启模型。  

## 高级功能

### Lua 脚本

安装 `fcitx5-lua` 后可使用 Lua 脚本功能。

内置显示时间、日期、系统信息的脚本。

详细的 Lua 脚本内容、权限等级限制请阅读 [脚本文档](./docs/SCRIPTS.md)。

### 码表输入

支持输入 `u` 后自动接 Unicode 码自动匹配码表。

可通过快捷键显式进入独立 Unicode 码表模式，默认绑定 `F9`，可在设置中修改或禁用。

支持 GB18030-2022 码表输入，默认按 `F7` 进入 GB18030 码表模式。

### D-Bus 接口

运行时提供 `org.cowtype.Input` 服务，可通过接口在脚本内进行切换语言等。

详细的 D-Bus 接口内容请阅读 [D-Bus 文档](./docs/DBUS.md)。

### Emoji 与符号功能

Emoji 和符号匹配可选启用并支持调整匹配顺序。

全球化：选择 Emoji 时可选择对应肤色（若该 Emoji 有相应变体的话），也可设置固定使用某种肤色。
> 👍👍🏻👍🏼👍🏽👍🏾👍🏿...

### 动态学习

默认启用动态学习选择单字和词语的频率并转为统计权重以优化体验。
可手动编辑权重或删除记忆。

记忆权重半衰期为 30 天。

## 语音输入

基于 ONNX + Paraformer 提供低占用高质量语音输入体验。

支持点按和长按快捷键触发语音输入。语音识别完全使用本地模型完成，支持配置自定义模型。

设置页面可下载并启用阿里达摩院 `paraformer-zh-streaming` 模型(开放授权)。
自备模型步骤见[语音模型说明](src-voice/paraformer/README.md)。

## 文本翻译

支持 14 种语言翻译[^languages]、支持智能分辨来源语言（默认翻译为中文，中文翻译为英文）。

通过 [Bilibili Index-Translate](https://index-translate.bilibili.com/site/home.html) (开放使用) 或自定义 OpenAI 兼容 API 调用翻译模型。
通过 Ollama 等部署的本地模型可通过自定义 OpenAI 兼容 API 调用。
推荐使用 Claude Haiku 5.5 等小模型。

设置默认关闭。支持一键启用 Bilibili Index-Translate 。

API Key 仅支持通过环境变量或桌面密钥环读取。详见[互译说明](src-translate/README.md)。

## GUI 设置

[![Please do not theme this app](https://stopthemingmy.app/badge.svg)](https://stopthemingmy.app)

打开 CowType 设置或运行 `cowtype-config` 即可调整输入、按键、语音和词库选项。

- 用设置中选择的快捷键切换中英文，默认 F6。
- 互译可配置自定义接口，快捷键默认 F10。
- 用数字键选词，PageUp/PageDown 翻页；也可开启方括号、减号和等号翻页。
- 自选语音快捷键、长按方式，以及是否保留语音实例。
- 下载或移除可选词库，按需增加词汇。
- 支持调整横竖排列。
- 更多详细选项可亲自体验。

## 开始使用

### 预编译包

GitHub Actions 已验证以下 Linux 目标的容器构建、安装包和插件测试：

| 发行版 | 架构 | 安装包 |
|---|---|---|
| Arch Linux / CachyOS / EndeavourOS | x86_64 | `.pkg.tar.zst` |
| Fedora 45 | x86_64、ARM64 | `.rpm` |
| openSUSE Tumbleweed | x86_64 | `.rpm` |
| openSUSE Leap 16.0 | x86_64 | `.rpm` |
| Debian unstable | x86_64、ARM64 | `.deb` |
| Ubuntu 26.04 | x86_64、ARM64 | `.deb` |
| Deepin 23 | x86_64 | `.deb` |
| Deepin 25 | x86_64、ARM64、LoongArch64 | `.deb` |
| openKylin 3.0 | x86_64 | `.deb` |

在 [Releases](https://github.com/0xarch/CowType/releases) 下载对应的发布包，
或在 [Actions](https://github.com/0xarch/CowType/actions/workflows/linux-packages.yml) 中打开成功的运行，从 Artifacts 下载（下载 Actions 产物需要登录 GitHub）定期主线构建。

注：主线构建不保证总是新于发布包。主线构建可能在部分情况下存在问题。

请使用发行版的软件包管理器安装对应的包。Debian unstable 和 openSUSE Tumbleweed 都是滚动目标，安装包面向各自的原生依赖；Deb 包不保证兼容 Debian 稳定版或 Ubuntu，Tumbleweed 的 RPM 不保证兼容 Leap 或 Fedora。

手动构建的依赖与工具链准备见[构建说明](docs/BUILD.md#fcitx5-版本兼容)。

上表中的用户可以直接从本仓库快速构建最新代码。

先安装依赖，再下载项目并运行根目录脚本，这里以 Arch Linux 为例：

```sh
sudo pacman -S --needed base-devel git cmake ninja rust cargo fcitx5 libime boost openssl librsvg gtk4 libadwaita python python-gobject
git clone https://github.com/0xarch/CowType.git
cd CowType
bash build.sh --check
bash build.sh arch
```

Debian/Deepin/openKylin/Ubuntu 最后需运行 `bash build.sh deb`，Fedora/openSUSE 则为 `bash build.sh rpm`。

脚本下载并校验默认词库和编译依赖，完成生产构建后将安装包放在 `dist/`。请用普通用户运行，首次构建需要网络；不会自动安装软件。生产构建不编译或运行开发测试，开发者可按[构建与打包说明](docs/BUILD.md)单独运行完整测试。

详细的原生打包流程和自动发布规则见[打包说明](packaging/README.md)；其他环境的依赖、手动构建与高级选项见[构建文档](docs/BUILD.md)。

安装或升级完成后需重新启动 Fcitx5 以加载插件。打开应用菜单中的 **CowType 设置**，或运行 `cowtype-config` 调整偏好。

## 参与

欢迎[提交 Issue](https://github.com/0xarch/CowType/issues)。反馈时请附带系统、桌面环境信息和复现步骤；
分享日志前请检查是否包含个人信息。

参与开发可从[项目结构](STRUCTURES.md)和[构建与打包说明](docs/BUILD.md)开始。

## 致谢

- [Fcitx5](https://github.com/fcitx/fcitx5)：本项目依赖的输入法框架
- [libime](https://github.com/fcitx/libime)：本项目依赖的拼音系统
- [OpenCC](https://github.com/BYVoid/OpenCC)：提供繁体输入支持的可选运行库
- [雾凇拼音](https://github.com/iDvel/rime-ice)：词库和英文词表
- [Rime 五笔字型](https://github.com/rime/rime-wubi)：五笔 86 码表
- [万象拼音](https://github.com/amzxyz/rime_wanxiang)：可选词库
- [Unicode CLDR](https://cldr.unicode.org/)：emoji 的中英文关键词
- [FunASR](https://github.com/modelscope/FunASR)：当前 Paraformer 实现参考
- [fcitx5-gb18030](https://github.com/openkylin/fcitx5-gb18030)：GB18030 内码输入实现参考
- [Zed](https://zed.dev)：代码编辑器
- [WowType](https://github.com/Gloridust/WowType)：灵感来源

## 许可证

本项目整体按 GPL3.0 许可证发布。详细的代码、图标、数据与模型各自的原始许可和署名见[版权与第三方归属](docs/ATTRIBUTION.md)。

可联系作者取得单独授权的固定版本源代码闭源使用许可（不包含此版本先前或之后的源代码使用许可。其余资源需参考[版权与第三方归属](docs/ATTRIBUTION.md)自行获取）。

[^languages]: 提供预设的简体中文、英语、日语、韩语、法语、德语、西班牙语、俄语、葡萄牙语、意大利语、阿拉伯语、越南语、泰语、印度尼西亚语支持。
