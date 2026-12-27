# Shipcheck · 发布核对

Check a release folder against the expected files and saved GitHub metadata. Offline and read-only by default.

[中文](README.md) · [Demo](https://qw7778821-lgtm.github.io/#shipcheck-skill) · [Download skill · ZIP](https://github.com/qw7778821-lgtm/shipcheck-skill/releases/latest/download/shipcheck-skill.zip)

[![Demo](demo.gif)](https://qw7778821-lgtm.github.io/#shipcheck-skill)

## Getting started

With Node.js and npx, run this command and select your agent. Prefer a manual install? Use the ZIP above.

```sh
npx skills add qw7778821-lgtm/shipcheck-skill --skill shipcheck
```

[CLI and anonymous install statistics](https://skills.sh/docs/faq)

Unzip the skill and point your agent at [SKILL.md](SKILL.md). Ask it to compare your tested files with a saved release response. Python 3.9+ is required. No other dependencies.

```sh
python3 shipcheck.py dist --expect App-Mac.zip App.exe
python3 shipcheck.py dist --expect App-Mac.zip App.exe --release release.json --tag v1.0.0
```

On Windows replace python3 with py -3. Keep the single GitHub Release API response outside dist. Supply the expected filenames from your release plan and retain the original test hashes separately. Add `--write` only when you want to create a checksum manifest. A match establishes byte equality with the supplied reference. It does not prove functionality, code signing or safety.

If this helped, a star makes the project easier to find again.

---

[Silk Web](https://github.com/qw7778821-lgtm/silk-web)　·　[Flow Island · 灵境岛](https://github.com/qw7778821-lgtm/flow-island)　·　[QW Studio](https://qw7778821-lgtm.github.io/)　·　[MIT](LICENSE)
