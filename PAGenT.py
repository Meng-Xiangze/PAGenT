"""Start the local PAGenT workbench in this Python process."""
import sys
from pathlib import Path


def main():
    root = Path(__file__).resolve().parent
    sys.path[:0] = [str(root / d) for d in ('', 'workbench', 'mechanism', 'mechanism_agent')]
    if not (root / 'workbench/polymer_pathway_ui/static/index.html').is_file():
        print('请先构建工作台 / Build the workbench first\n'
              'npm --prefix workbench/frontend ci\nnpm --prefix workbench/frontend run build\npython PAGenT.py', file=sys.stderr)
        return 1
    try:
        from polymer_pathway_ui.server import main as run_workbench
    except ModuleNotFoundError as exc:
        print(
            f"缺少依赖 {exc.name}。请在仓库目录运行：\n"
            "python -m pip install -r requirements.txt\n"
            f"Missing dependency {exc.name}. Run the installation command above.",
            file=sys.stderr,
        )
        return 1
    run_workbench()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
