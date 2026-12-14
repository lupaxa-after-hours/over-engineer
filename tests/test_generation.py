"""Generation stays internally consistent, and fictional."""

import pytest

from lupaxa.over_engineer import generate
from lupaxa.over_engineer.errors import ConfigError, UsageError
from lupaxa.over_engineer.factory import Request
from lupaxa.over_engineer.model import DISCLAIMER


def test_seed_repeats_the_same_proposal() -> None:
    """The same seed and problem produce the same proposal."""
    first = generate(Request(problem="Add two numbers together", seed=7))
    second = generate(Request(problem="Add two numbers together", seed=7))
    assert first.to_dict() == second.to_dict()


def test_estimates_reconcile() -> None:
    """Annual cost, contingency, maintenance, and duration all add up."""
    proposal = generate(Request(problem="Remind me to water one plant", seed=3, level="4"))
    money = proposal.estimates
    delivery = money.development_budget + money.infrastructure_budget + money.consultancy_budget + money.licensing + money.staffing_cost
    assert money.annual_operational == money.monthly_operational * 12
    assert money.contingency == delivery * 15 // 100
    assert money.maintenance == money.annual_operational * 20 // 100
    assert money.total_cost_of_ownership == delivery + money.annual_operational + money.contingency + money.maintenance
    assert sum(phase.months for phase in proposal.phases) == money.total_months
    duration = money.discovery_months + money.testing_months + money.procurement_months + money.deployment_months + money.implementation_months
    assert duration == money.total_months
    assert money.fictional is True
    assert proposal.disclaimer == DISCLAIMER


def test_dependencies_only_name_earlier_services() -> None:
    """A service never depends on itself or on a service that appears later."""
    proposal = generate(Request(problem="Keep a list of packed lunches", seed=11, level="5"))
    names = [service.name for service in proposal.services]
    assert len(names) == len(set(names))
    for index, service in enumerate(proposal.services):
        assert service.name not in service.dependencies
        assert set(service.dependencies) <= set(names[:index])


def test_higher_level_is_larger() -> None:
    """Level 5 asks for more services and more time than level 1."""
    low = generate(Request(problem="Show today's date", level="1", seed=1))
    high = generate(Request(problem="Show today's date", level="5", seed=1))
    assert len(high.services) > len(low.services)
    assert high.estimates.total_months > low.estimates.total_months
    assert sum(member.headcount for member in high.team) > sum(member.headcount for member in low.team)


def test_require_and_exclude_technologies() -> None:
    """Required technologies appear, and excluded technologies do not."""
    proposal = generate(Request(problem="Rename a single file", seed=2, styles=("enterprise",), required_technologies=("COBOL",), excluded_technologies=("Java",)))
    names = {item.name for item in proposal.technologies}
    assert "COBOL" in names
    assert "Java" not in names


def test_score_and_risks_stay_in_range() -> None:
    """Scores sit between 0 and 100, and risk severity is probability times impact."""
    proposal = generate(Request(problem="Count how many teas the office drinks", seed=4))
    assert 0 <= proposal.score.overall <= 100
    assert proposal.score.fictional is True
    for risk in proposal.risks:
        assert risk.severity == risk.probability * risk.impact
    assert proposal.scope[0].original is True
    assert any(not item.original for item in proposal.scope[1:])


def test_unknown_style_is_rejected() -> None:
    """An unknown style is a configuration error, not a silent fallback."""
    with pytest.raises(ConfigError):
        generate(Request(problem="Add two numbers together", styles=("not-a-style",)))


def test_empty_problem_is_rejected() -> None:
    """A blank problem is a usage error."""
    with pytest.raises(UsageError):
        generate(Request(problem="   "))
