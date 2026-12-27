---
name: shipcheck
description: Verify a release folder against the exact files approved for distribution, prepare SHA256SUMS.txt and compare published GitHub release assets. Use for preflight, failed downloads, or a post-publish check on macOS and Windows. Does not publish or run binaries.
---

# Shipcheck

回答「用户下载到的，是我们刚刚测过的那一份吗？」。从用户要求、交付清单和实际测试记录中确定版本、系统、架构和明确的文件名。文件名与版本不一致时先查构建日志。不要把目录枚举结果本身当成计划清单。

## 发布前

- 先绑定测试证据。记录被测文件的来源、对应提交、原生测试结果及 SHA-256。对于压缩包，在解压出的程序上做验证。若只能交叉编译，直接标为未完成原生验证。未经用户授权不启动来源未知的程序。
- 在独立交付目录运行 [shipcheck.py](shipcheck.py)。使用当前 Skill 目录下脚本的绝对路径，按实际情况替换下列示例。Mac 可用 python3，Windows 可用 py -3。要求 Python 3.9 或更新版本，无第三方依赖。

```sh
python3 shipcheck.py dist --expect "App-Mac.zip" "App.exe"
```

- 多出、缺少、空文件、同名冲突、ZIP 中同一路径同时用作文件和文件夹、链接、无效 ZIP、清单不符都需要查明原因。不要为了通过而删除用户文件或重写已有校验清单。临时文件另建目录隔离，复制已验收的文件，复核复制前后的摘要。ZIP 检查只覆盖基本结构、路径与 CRC，不保证内容安全。
- 用户让你准备发行包时，可在通过检查后给同一命令加 `--write` 生成清单。清单不包含自身。保留命令输出，与已有的独立测试摘要对照，尤其检查同名文件被重新构建的情况。
- 检查 README 的下载文件名、系统要求、签名状态。只有用户明确要求发布时才进行发布，脚本不会代发。对可能已经成功的发布，先核实已有标签和附件，避免重复操作。

## 发布后

使用已经获准读取的 GitHub Release 元数据，保存到交付目录之外。例如已登录并有访问权时，可使用 `gh api repos/OWNER/REPO/releases/tags/TAG > release.json`。PowerShell 旧版本可能输出 UTF-16，请保存为 UTF-8。不要把凭据粘到命令或报告里。

```sh
python3 shipcheck.py dist --expect "App-Mac.zip" "App.exe" --release release.json --tag v1.0.0
```

核实元数据来自目标仓库，版本和提交正确。脚本比较标签、文件集合、上传状态、大小和远端 SHA-256，包括校验清单自身。若平台缺少摘要，报告无法核实，可另在临时目录下载公开附件并独立计算摘要。不要让远端清单替代本地的已知测试基准。

## 汇报

先说能否交付，再列影响用户的差异和仍缺失的证据。区分文件一致、原生测试、代码签名与实际下载体验。只做了本地核对时不要宣称远端一致。任意失败时保留原物，报告最小的下一步。若用户只询问一个具体问题，直接回答该问题。
