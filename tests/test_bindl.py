from pathlib import Path

from bindl.config import Config
from bindl.lib import clean_asset_name
from bindl.models import AssetInfo, GitHubReleaseInfo


def test_config_and_target_name(tmp_path: Path):
    config_path = tmp_path / "foo.toml"
    config_path.write_text(
        """
[source]
github = "example/foo"
included-release-files = ['.*linux.*\\.tar\\.gz$']

[target]
gz-pattern = "{release_name}/{asset_name_cleaned|strip_tar}/{name|basename}.gz"
""",
    )
    config = Config.from_toml_path(config_path)
    assert config.temp_dir_identifier == "example__foo"
    assert config.source.included_release_files[0].match("foo-linux-amd64.tar.gz")

    release = GitHubReleaseInfo(data={}, name="v1.0", project_name="foo")
    target = config.target.make_target_gz_name(
        asset=AssetInfo(data={}, name="foo-v1.0-linux-amd64.tar.gz"),
        asset_name_cleaner=lambda name: clean_asset_name(name, release),
        name="foo-v1.0/bin/foo",
        output_root=Path("/out"),
        release_name="v1.0",
    )
    assert target == Path("/out/v1.0/linux-amd64/foo.gz")
