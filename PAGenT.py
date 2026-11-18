"""Start the local PAGenT workbench in this Python process."""
import sys


def main():
    try:
        from polymer_pathway_ui.server import main as run_workbench
    except ModuleNotFoundError as exc:
        print(
            f"缺少依赖 {exc.name}。请在仓库目录运行：\n"
            "python -m pip install -r mechanism/requirements.txt -e ./mechanism_agent -e ./workbench\n"
            f"Missing dependency {exc.name}. Run the installation command above.",
            file=sys.stderr,
        )
        return 1
    run_workbench()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
