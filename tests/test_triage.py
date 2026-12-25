from scope_recon.probe import ProbeResult
from scope_recon.triage import prioritize
def test_admin_ranks_above_www():
    www = ProbeResult("www.example.com", 200, "", [])
    admin = ProbeResult("admin.example.com", 200, "", [])
    ranked = prioritize([www, admin])
    assert ranked[0].host == "admin.example.com"
    assert ranked[0].priority > ranked[1].priority
    assert "admin" in ranked[0].reason