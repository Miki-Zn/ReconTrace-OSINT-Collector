from datetime import datetime, timezone

from .collectors.base import isolated
from .collectors.metadata_collector import metadata
from .collectors.scenarios import CASES, certificates, mail, registration
from .fixtures import DIGESTS
from .policy import read_policy
from .models import CollectorResult, Dossier, Status


def run(case=None, names=(), timeout=False):
    if case is not None and case not in CASES:
        raise ValueError("Select a built-in exercise")
    if not case and not names or timeout and not case or any(n not in DIGESTS for n in names):
        raise ValueError("Invalid selection")
    policy, digest = read_policy()
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    results = [
        isolated("Mail", bool(case), lambda: mail(case)),
        isolated("Certificates", bool(case), lambda: certificates(case, timeout)),
        isolated("Registration", bool(case), lambda: registration(case, policy["recent_days"])),
        isolated("Metadata", bool(names), lambda: metadata(names, policy)),
        CollectorResult("Reputation", Status.SKIPPED, "Not evaluated in this edition"),
    ]
    states = {r.status for r in results} - {Status.SKIPPED}
    overall = (Status.SUCCESS if states == {Status.SUCCESS} else
               Status.ERROR if states == {Status.ERROR} else Status.PARTIAL)
    return Dossier(case or "Fixture review", now, results, overall, policy, digest)
