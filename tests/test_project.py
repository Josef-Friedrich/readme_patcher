from pathlib import Path

import pytest
import responses

from readme_patcher.project import Project
from tests.helper import TEST_FILES_FOLDER, activate_requests_mock, project

project_uv = Project(Path(TEST_FILES_FOLDER) / "project_uv")


def test_poetry() -> None:
    assert project.py_project
    assert project.py_project.name_normalized == "readme-patcher"
    assert (
        project.py_project.repository
        == "https://github.com/Josef-Friedrich/readme_patcher"
    )


def test_uv() -> None:
    assert project_uv.py_project
    assert project_uv.py_project.name_normalized == "readme-patcher"
    assert (
        project_uv.py_project.repository
        == "https://github.com/Josef-Friedrich/readme_patcher"
    )


@pytest.mark.parametrize(
    "urls",
    ["", '[project.urls]\nDocumentation = "https://example.com/docs"\n'],
)
def test_patch_without_repository_url(tmp_path: Path, urls: str) -> None:
    (tmp_path / "pyproject.toml").write_text(
        '[project]\nname = "example"\nversion = "1.0"\n' + urls
    )
    (tmp_path / "README_template.rst").write_text("Hello {{ py_project.name }}\n")
    temporary_project = Project(tmp_path)

    assert temporary_project.py_project
    assert temporary_project.py_project.repository is None
    assert temporary_project.patch() == ["Hello example\n"]
    assert (tmp_path / "README.rst").read_text() == "Hello example\n"


@activate_requests_mock
def test_patch_with_source_url(tmp_path: Path) -> None:
    responses.get(
        "https://api.github.com/repos/Josef-Friedrich/readme_patcher",
        json={"full_name": "Josef-Friedrich/readme_patcher"},
    )
    (tmp_path / "pyproject.toml").write_text(
        '[project]\nname = "example"\nversion = "1.0"\n'
        '[project.urls]\nSource = "https://github.com/Josef-Friedrich/readme_patcher"\n'
        '[[tool.readme_patcher.file]]\nsrc = "README_template.rst"\ndest = "README.rst"\n'
    )
    (tmp_path / "README_template.rst").write_text("{{ badge.github_workflow() }}")
    temporary_project = Project(tmp_path)

    assert temporary_project.py_project
    assert (
        temporary_project.py_project.repository
        == "https://github.com/Josef-Friedrich/readme_patcher"
    )
    assert (
        "https://github.com/Josef-Friedrich/readme_patcher/actions/workflows/tests.yml"
        in (temporary_project.patch()[0])
    )


def test_repository_url_takes_precedence_over_source(tmp_path: Path) -> None:
    (tmp_path / "pyproject.toml").write_text(
        '[project]\nname = "example"\nversion = "1.0"\n[project.urls]\n'
        'Repository = "https://example.com/repository"\n'
        'Source = "https://example.com/source"\n'
    )
    temporary_project = Project(tmp_path)

    assert temporary_project.py_project
    assert temporary_project.py_project.repository == "https://example.com/repository"
