from collections.abc import Callable

from ..models import CollectorResult, Status


def isolated(name: str, enabled: bool, collect: Callable[[], CollectorResult]):
    if not enabled:
        return CollectorResult(name, Status.SKIPPED, "Not requested")
    try:
        return collect()
    except TimeoutError:
        return CollectorResult(name, Status.ERROR, "Simulated timeout; coverage unknown")
    except Exception as exc:
        # Never put raw exception messages or host paths into a dossier.
        return CollectorResult(name, Status.ERROR, f"Could not finish: {type(exc).__name__}")
