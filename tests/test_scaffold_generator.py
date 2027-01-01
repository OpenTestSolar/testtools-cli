import os
import subprocess
import sys
from pathlib import Path

from src.testtools_cli.generator.scaffold_generator import ScaffoldGenerator, LangType


def test_python_scaffold_e2e(tmp_path: Path) -> None:
    workdir = tmp_path / "generated tool"
    subprocess.run(
        [sys.executable, "-m", "testtools_cli.cli", "init", "--workdir", str(workdir)],
        cwd=Path(__file__).resolve().parents[1] / "src",
        input="demo\npython\n",
        text=True,
        check=True,
    )

    # 在生成的项目中使用它自己的锁文件和虚拟环境，避免误用 CLI 的依赖或执行外层测试。
    env = os.environ.copy()
    env.pop("VIRTUAL_ENV", None)
    env["UV_PROJECT_ENVIRONMENT"] = str(workdir / ".venv")
    subprocess.run(
        [
            "uv",
            "run",
            "--frozen",
            "--python",
            sys.executable,
            "python",
            "-I",
            "-m",
            "pytest",
            "-q",
            "tests/test_load.py",
            "tests/test_run.py",
        ],
        cwd=workdir,
        env=env,
        check=True,
    )


def test_create_ginkgo_scaffold() -> None:
    gen = ScaffoldGenerator(
        lang=LangType.Golang, testtool_name="ginkgo", workdir="/tmp/tool/ginkgo"
    )
    gen.generate()
