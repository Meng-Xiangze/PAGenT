# Windows x64 便携包

当前包版本为 0.7.1。先在 [前端](../../workbench/README.md) 安装依赖并构建，然后在项目根目录执行。

```powershell
python packaging/check_payload.py
python packaging/windows/build.py --source . --out dist --source-ref "$(git rev-parse HEAD)"
python packaging/windows/smoke.py dist/PAGenT-0.7.1-Windows-x64.zip
```

[运行清单](../runtime_manifest.py) 选取引擎、研究会话、只读案例、证据、已构建工作台和独立计算接口。源代码、测试、计算轨迹和可读报告留在 Git 供复核。包内不含个人工作区、模型密钥或 PySCF 环境。运行 `PAGenT.cmd` 使用随附的 Python。可选 `Install-DFT.cmd` 使用本机 Python 创建单独的 `.dft` 环境。

构建校验 Python 3.13.17 x64 嵌入版与锁定 wheel 的 SHA-256。离线构建可传入 `--embed-zip` 和 `--wheelhouse`。Windows 启动验收在含中文及空格的目录里检查启动、静态资源、模拟研究、重放、导出与重启。手动运行 [Release packages](../../.github/workflows/release-packages.yml) 工作流会上传 ZIP 与校验值，发布 GitHub Release 需另行操作。
