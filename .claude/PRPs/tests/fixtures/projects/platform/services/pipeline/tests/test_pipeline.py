from pipeline import total_revenue


def test_total_revenue_sums_order_totals():
    assert total_revenue([{"total": 100}, {"total": 250}]) == 350
