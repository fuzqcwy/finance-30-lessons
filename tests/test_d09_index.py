"""D09：讲义里引用的回报拆解、回购、指数权重和真实案例数字。"""

import pytest

from scenarios import d09_extras as ex, d09_index_weight as iw, d09_real_cases as rc, d09_return_split as rs


def test_buyback_raises_eps_but_not_wealth():
    b = rs.buyback(20)
    assert b["shares"] == 97 and b["eps_change"] == pytest.approx(.031, abs=.001)
    # 你手里的总价值和分红一样：19.40 + 0.60
    assert b["fair_price"] == pytest.approx(20)
    assert rs.buyback(40)["eps_change"] == pytest.approx(.015, abs=.001)
    assert rs.buyback(20, new_shares=3)["eps_change"] == pytest.approx(0)


def test_cap_weight_hides_what_most_companies_do():
    m = iw.SCENES["巨头 +20%，其余 −5%"]
    assert iw.index_return(m, iw.weights(iw.CAPS)) == pytest.approx(.05)
    assert iw.index_return(m, [.1] * 10) == pytest.approx(-.025)
    assert iw.effective_n([.1] * 10) == pytest.approx(10)
    assert iw.effective_n(iw.weights(iw.CAPS)) == pytest.approx(5)


def test_cap_weighted_flows_press_every_stock_equally():
    p = iw.buy_pressure(100, iw.weights(iw.CAPS))
    assert max(p) == pytest.approx(min(p)) == pytest.approx(.1)
    q = iw.buy_pressure(100, [.1] * 10)
    assert q[1] > q[0]


def test_spx_one_year_is_valuation_ten_years_is_earnings():
    y = rc.split(*rc.SPX[2022], *rc.SPX[2023])
    assert y["盈利"] < .01 and y["估值"] == pytest.approx(.232, abs=.001)
    assert rc.split(*rc.SPX[2015], *rc.SPX[2025])["盈利占比"] == pytest.approx(.78, abs=.01)
    for a, b in ((2021, 2022), (2023, 2024), (2024, 2025)):
        d = rc.split(*rc.SPX[a], *rc.SPX[b])
        assert (1 + d["盈利"]) * (1 + d["估值"]) == pytest.approx(1 + d["价格"])


def test_apple_eps_up_while_profit_flat():
    d = rc.apple(2021, 2024)
    assert d["净利润"] == pytest.approx(-.010, abs=.001) and d["EPS"] == pytest.approx(.084, abs=.001)
    assert d["股数"] == pytest.approx(-.086, abs=.001)


def test_concentration_and_blackout_facts():
    assert sum(rc.SPY_TOP10.values()) == pytest.approx(36.6, abs=.05)
    for rows in ex.WINDOWS.values():
        assert abs(rows["代理静默期"][1] - rows["其他"][1]) < .005


@pytest.mark.parametrize("mod", [rs, iw, rc, ex])
def test_scripts_run(mod, capsys):
    mod.main()
    assert "###" in capsys.readouterr().out
