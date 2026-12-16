"""Puts the skill (`skills/great-tables/`) in the package, as `great_tables/_skill/`, for the MCP
server to serve."""

import shutil
from pathlib import Path

from setuptools import setup
from setuptools.command.build_py import build_py


class _BuildPy(build_py):
    def run(self) -> None:
        super().run()
        skill = Path(__file__).parent / "skills" / "great-tables"
        shutil.copytree(skill, Path(self.build_lib) / "great_tables" / "_skill", dirs_exist_ok=True)


setup(cmdclass={"build_py": _BuildPy})
