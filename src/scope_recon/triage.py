from dataclasses import dataclass
from scope_recon.probe import ProbeResult


@dataclass
class TriagedResult(ProbeResult):
    priority: int
    reason: str


def prioritize(results: list[ProbeResult]) -> list[TriagedResult]:
    """生きてるホストに優先度と理由を付け、点が高い順に並べて返す。"""
    triaged = []
    for r in results:
        score = 0
        reason = ""
        if "admin" in r.host:
            score = 100
            reason = "admin"
        elif "dev" in r.host:
            score = 99
            reason = "dev"
        triaged.append(
            TriagedResult(
                host=r.host,
                status=r.status,
                title=r.title,
                tech=r.tech,
                priority=score,
                reason=reason,
            )
        )
    return sorted(triaged, key=lambda t: t.priority, reverse=True)