# Fresh GitHub installation / GitHub 新副本安装核验

Verified code commit: `ce08f0ea3a559328a6b6651a6f8f57ae9ef0cad9`.

A new checkout was cloned from GitHub and fast-forwarded to this source commit. A new Python virtual environment was created without system site packages, then installed using the README commands. `pip check` reported no broken requirements. All 22 runtime Python files matched the tested byte hashes.

从 GitHub 重新克隆并快进到上述源码提交，在不继承系统依赖的全新虚拟环境中按 README 安装；依赖检查通过，22 个运行时文件与受测摘要逐一相符。

| Check | Result |
|---|---|
| Workbench regression | 154/154, 131.237 s |
| Agent regression | 8/8, 0.200 s |
| Brand, blank editor, bilingual rule descriptions/formulas/references | Passed |
| Real PMMA request and same-conversation recovery | 3 API requests, 0 tool errors, 1 user message |
| Real search/replay | 1 path, 2 physical steps, 0 photons; 66 events/82 transitions verified |
| SVG and bilingual export | XML valid; 34-member handoff |

The initial isolated checkout had no connection settings. Its first attempt made zero API requests. After the existing encrypted connection was made available through its documented environment-variable path, the original request resumed in the same conversation without retyping or duplication. The encrypted key and raw model context stay outside this package.

独立副本最初未配置模型连接，首次尝试没有调用 API。复用本机已有加密配置后，在同一对话恢复了原请求，无需重输，也没有重复用户消息。最初的错误记录保留在测试目录。

Reproduction from the repository root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r mechanism/requirements.txt -e mechanism_agent -e workbench
python -m pip check
python -m unittest discover -s workbench/tests -v
python -m unittest discover -s mechanism_agent/tests -v
polymer-pathway-ui --port 8893 --data work/verification
```

Set up the model through **Model settings**, or point `POLYMER_MECHANISM_CONNECTION` to an existing private connection file. The pinned environment used here is recorded in [CLEAN_ENVIRONMENT.txt](CLEAN_ENVIRONMENT.txt).

![Verified clean installation](ui/clean-install-pmma.jpg)

[Machine receipt](clean_install_receipt.json) · [Bilingual handoff](ui/PMMA_CLEAN_INSTALL_HANDOFF.zip)
