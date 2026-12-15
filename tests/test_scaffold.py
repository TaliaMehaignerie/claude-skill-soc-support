import partner_desk


def test_package_paths():
    assert partner_desk.DATA_DIR.name == "data"
    assert partner_desk.OUTPUTS_DIR.parent == partner_desk.REPO_ROOT
