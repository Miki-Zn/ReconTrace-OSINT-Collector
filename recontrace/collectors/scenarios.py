"""Scripted evidence cards, not adapters to public registries."""
from datetime import date

from ..models import CollectorResult, Status

CASES = ("draft.invalid", "reviewed.invalid")
AS_OF = date(2025, 1, 15)


def mail(case):
    draft = case == CASES[0]
    records = {
        "A": "192.0.2.10", "AAAA": "2001:db8::10", "MX": f"10 mail.{case}",
        "NS": f"ns.{case}", "TXT": "v=spf1 -all",
        "DMARC": None if draft else "v=DMARC1; p=reject",
    }
    notes = []
    if not records["DMARC"]:
        notes.append("No DMARC policy in the exercise. Review mail settings before release.")
    return CollectorResult("Mail", Status.SUCCESS, "Fictional non-sending domain", {
        "records": records, "SPF": "present / deny all",
        "DMARC": "absent" if draft else "present / reject",
    }, notes)


def certificates(case, timeout):
    if timeout:
        raise TimeoutError
    entries = [f"www.{case}", f"*.www.{case}", f"WWW.{case}."]
    if case == CASES[0]:
        entries.append(f"preview.{case}")
    names = sorted({item.lower().rstrip(".").removeprefix("*.") for item in entries})
    notes = ["Check whether the preview label belongs in the release inventory."] if len(names) > 1 else []
    return CollectorResult("Certificates", Status.SUCCESS, "Labels only; not active hosts",
                           {"entries": entries, "labels": names}, notes)


def registration(case, recent_days):
    created = date(2025, 1, 10) if case == CASES[0] else date(2023, 5, 2)
    age = (AS_OF - created).days
    return CollectorResult("Registration", Status.SUCCESS, "Snapshot clock, not run time", {
        "registrar": "Mock Registry", "created": created.isoformat(),
        "expires": "2027-01-10", "status": "ok", "as_of": AS_OF.isoformat(), "age_days": age,
    }, ["Recent registration in this exercise is not evidence of abuse."] if age < recent_days else [])
