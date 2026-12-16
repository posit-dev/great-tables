"""Puts the skills (`skills/*/`) in the package, as `great_tables/_skills/`, for the MCP server to
serve."""

import shutil
from pathlib import Path

from setuptools import setup
from setuptools.command.build_py import build_py


class _BuildPy(build_py):
    def run(self) -> None:
        super().run()
        for skill in sorted((Path(__file__).parent / "skills").iterdir()):
            if (skill / "SKILL.md").is_file():
                to = Path(self.build_lib) / "great_tables" / "_skills" / skill.name
                shutil.copytree(skill, to, dirs_exist_ok=True)


setup(cmdclass={"build_py": _BuildPy})
