from service import ReservationService


def test_service():
    service = ReservationService({'A': 5})
    assert service.reserve('r1', 'A', 5) == (201, {'id': 'r1'})
    assert service.reserve('r2', 'A', 1) == (409, {'detail': 'insufficient_stock'})
    assert service.cancel('r1') == (204, None)
    assert service.reserve('r2', 'A', 1) == (201, {'id': 'r2'})
    assert service.state() == {'available': {'A': 4}, 'active_ids': ['r2']}
