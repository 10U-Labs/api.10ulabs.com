from __future__ import annotations

import fixtures

_WAN_POPS = ("a", "b")
_ASKED_FOR = 2
_SEGMENTS = {
    ("a", "fork"): 165.0, ("fork", "junction"): 415.0, ("junction", "b"): 1264.0,
    ("a", "hub"): 476.0, ("hub", "b"): 1565.0,
    ("fork", "hub"): 162.0, ("hub", "junction"): 281.0,
}
_TRANSIT = ("fork", "hub", "junction")
_DIVERSE_PAIR_MILES = 1844.0 + 2041.0
ARTIFACTS = fixtures.synthesis_over_segments(_WAN_POPS, _SEGMENTS, _ASKED_FOR, _TRANSIT)
_MESH = fixtures.mesh_circuits(ARTIFACTS)


def test_the_pair_is_drawn_with_the_circuits_the_tenant_asked_for() -> None:
    assert len(_MESH) == _ASKED_FOR


def test_the_two_circuits_share_no_city_but_the_two_wan_pops() -> None:
    transit = [city for drawn_circuit in _MESH for city in drawn_circuit.pop_ids[1:-1]]
    assert sorted(transit) == sorted(set(transit))


def test_the_circuits_run_over_the_diverse_pair_the_fiber_was_selected_for() -> None:
    assert sum(drawn_circuit.distance_miles for drawn_circuit in _MESH) == _DIVERSE_PAIR_MILES
