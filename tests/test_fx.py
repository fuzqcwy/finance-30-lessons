import pytest

from tools import fx


def test_cip_forward_textbook_example():
    # USDCNY 即期 7.20，CNY 3M 利率 2%，USD 3M 利率 4%，期限 0.25 年
    f = fx.forward_rate(spot=7.20, r_quote=0.02, r_base=0.04, t=0.25)
    assert f == pytest.approx(7.20 * 1.005 / 1.01)
    assert f < 7.20  # 高息货币（USD）远期贴水


def test_basis_makes_usd_more_expensive_for_non_us_investor():
    s, r_jpy, r_usd, t = 150.0, 0.005, 0.04, 0.25
    no_basis = fx.hedge_cost(s, fx.forward_rate(s, r_jpy, r_usd, t), t)
    neg_basis = fx.hedge_cost(s, fx.forward_rate(s, r_jpy, r_usd, t, basis=-0.003), t)
    assert neg_basis > no_basis


def test_hedged_yield_equals_domestic_rate_plus_basis_when_asset_earns_usd_rate():
    s, r_jpy, r_usd, t, b = 150.0, 0.005, 0.04, 0.25, -0.003
    f = fx.forward_rate(s, r_jpy, r_usd, t, basis=b)
    assert fx.hedged_yield(r_usd, s, f, t) == pytest.approx(r_jpy + b)


def test_implied_basis_roundtrip():
    s, r_jpy, r_usd, t, b = 150.0, 0.005, 0.04, 0.25, -0.0025
    f = fx.forward_rate(s, r_jpy, r_usd, t, basis=b)
    assert fx.implied_basis(s, f, r_jpy, r_usd, t) == pytest.approx(b)


def test_carry_trade_pnl_flat_fx_earns_rate_differential():
    pnl = fx.carry_trade_pnl(funding_notional=15_000, r_fund=0.005, r_invest=0.04,
                             spot_open=150, spot_close=150, t=1.0)
    # 15,000 日元 → 100 美元 → 104 美元 → 15,600 日元；还 15,075
    assert pnl == pytest.approx(525)


def test_carry_trade_pnl_funding_currency_rally_wipes_out_carry():
    pnl = fx.carry_trade_pnl(15_000, 0.005, 0.04, spot_open=150, spot_close=142, t=1.0)
    assert pnl < 0
