from pathlib import Path

from delivery_s3_temporary_links.utils.read_yml import read_config


def test_read_config_returns_dict_for_valid_yaml(path_config: Path) -> None:
    """Тест прочитает конфиг и вернёт dict для валидного yml"""

    result = read_config(path_seed=str(path_config))

    assert result == {
        "buckets": [
            {
                "name": "test-bucket",
                "objects": [
                    {"name": "name-test1", "status": "private"},
                    {"name": "name-test2", "status": "public"},
                ],
            }
        ]
    }


def test_read_config_returns_none_for_missing_file(tmp_path: Path) -> None:
    """Тест вернёт None если нет файла"""

    config_path = tmp_path / "config.yml"
    result = read_config(path_seed=str(config_path))

    assert result is None
