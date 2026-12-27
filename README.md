# Shipcheck · 发布核对

同名安装包可能来自两次构建。把本地测试包和 GitHub 发布记录对照，找出错传、漏传和内容变化。

Check a release folder against the expected files and saved GitHub metadata. Offline and read-only by default. [English →](README.en.md)

**[看核对演示](https://qw7778821-lgtm.github.io/#shipcheck-skill)**　·　[下载 Skill · ZIP](https://github.com/qw7778821-lgtm/shipcheck-skill/releases/latest/download/shipcheck-skill.zip)

[![同名安装包可能来自两次构建。把本地测试包和 GitHub 发布记录对照，找出错传、漏传和内容变化。](demo.gif)](https://qw7778821-lgtm.github.io/#shipcheck-skill)

## 一句话开始

已安装 Node.js 和 npx 时，可在终端运行下面这条命令，按提示选择助手。也可以直接下载上面的 ZIP。

```sh
npx skills add qw7778821-lgtm/shipcheck-skill --skill shipcheck
```

[关于 CLI 与匿名安装统计](https://skills.sh/docs/faq)

解压后将整个 shipcheck 文件夹放进支持 SKILL.md 的助手技能目录，或把文件夹交给助手，告诉它：

> 用 Shipcheck 核对这一版 Mac 和 Windows 的交付包。把实测文件与 GitHub 正式附件逐一比较，列出没有证据的地方。只检查，别发布。

脚本使用 Python 3.9 及以上版本，仅依赖标准库。Mac、Windows 和 Linux 共用同一个包。不使用网络、密钥或上传接口。默认只读。

## 自己运行

只把要发的文件放进 dist，使用项目预定的文件名。第一次加 --write 会创建清单，不覆盖已有清单。

```sh
python3 shipcheck.py dist --expect App-Mac.zip App.exe --write
python3 shipcheck.py dist --expect App-Mac.zip App.exe --release release.json --tag v1.0.0
```

Windows 可将 python3 换成 py -3。release.json 是 GitHub 的单条 Release API 响应，取得后保存在 dist 之外。把输出与独立保存的测试摘要核对，避免用后来替换的文件给自己作证。

## 能查到什么

- 文件缺失、多余、空文件、文件名冲突、ZIP 路径或 CRC 异常。ZIP 展开大小上限为 2 GiB，条目上限 50,000。含符号链接的应用包需另外人工检查。
- 已有 SHA256SUMS.txt 按文件名顺序核对。格式为小写摘要、两个空格和文件名，末行需换行。
- 提供正式版 JSON 后，比较标签、草稿标记、附件清单、状态、大小与摘要。远端未提供摘要会报告无法确认。
- 一致仅说明字节匹配给定基准。应用是否可用、签名是否可信、测试是否真的执行过，仍需独立验证。

## Development

Run `python3 -m unittest -v` and then `python3 pack.py` in a clean checkout. The distribution includes only the instructions, checker and license. This is an independent, offline release artifact checker. The [open-sourcing skill](https://github.com/trailofbits/skills/tree/main/plugins/open-sourcing/skills/open-sourcing) inspired the narrow focus on release evidence.

如果它帮你在发布前发现了问题，欢迎点 Star。

---

[Silk Web](https://github.com/qw7778821-lgtm/silk-web)　·　[Flow Island · 灵境岛](https://github.com/qw7778821-lgtm/flow-island)　·　[QW Studio](https://qw7778821-lgtm.github.io/)　·　[MIT](LICENSE)
