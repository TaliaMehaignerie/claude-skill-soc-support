import pytest

from partner_desk.matrix import load_matrix


@pytest.fixture(scope="module")
def matrix():
    return load_matrix()


def test_matrix_loads_and_validates(matrix):
    assert matrix.meta.disclaimer
    assert len(matrix.severity_levels) == 5


def test_teams_include_every_team_named_in_the_posting(matrix):
    names = {t.name for t in matrix.teams.values()}
    for expected in [
        "SOC Support",
        "Security Operations / Tactical Response",
        "Detection Engineering",
        "Product Support",
        "Engineering",
        "Product",
        "Sales / CAMs",
        "Support Leadership",
    ]:
        assert expected in names


def test_call_brief_for_high_and_critical(matrix):
    assert set(matrix.outbound_call.call_prep_brief_for) == {"Critical", "High"}
    assert matrix.level("Critical").outbound_call == "required"


# The brief's scenario table, expressed as (category, escalated?) -> (severity, owner).
# This checks the matrix can produce every expected outcome; it is not the
# answer key, which lives in evals/ and is never shown to the model.
@pytest.mark.parametrize(
    "category, escalated, severity, owner",
    [
        ("business_email_compromise", False, "Critical", "soc_support"),        # T-001
        ("suspicious_sign_in", False, "Medium", "soc_support"),                 # T-002 before the VPN check lowers it to Low
        ("unauthorized_remote_access", False, "High", "tactical_response"),     # T-003
        ("identity_and_endpoint_compromise", False, "Critical", "tactical_response"),  # T-004
        ("credential_attack", True, "High", "tactical_response"),               # T-005
        ("product_behavior", False, "Medium", "soc_support"),                   # T-006
        ("data_ingestion", False, "Low", "product_support"),                    # T-007
    ],
)
def test_matrix_supports_each_scenario(matrix, category, escalated, severity, owner):
    cat = matrix.categories[category]
    if escalated:
        assert (cat.escalated_severity, cat.escalated_owner) == (severity, owner)
    else:
        assert (cat.default_severity, cat.owner) == (severity, owner)
    assert cat.comms_owner == "soc_support"
