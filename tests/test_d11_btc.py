"""D11：讲义里引用的边际定价、资金费率、减半和检验数字。"""

import pytest

from scenarios import d11_extras as ex, d11_funding as fd, d11_marginal_price as mp, d11_real_cases as rc


def test_same_cash_moves_thin_book_more():
    thick, thin = mp.buy(2000, 10)[0], mp.buy(2000, 2)[0]
    assert (thick, thin) == (102, 110)
    assert (thin - 100) * mp.COINS / 2000 == 5


def test_funding_scales_with_leverage_and_is_zero_sum():
    assert fd.annualize(.0001) == pytest.approx(.1095)
    assert fd.cost(.0001, 5, 30)[1] == pytest.approx(.045)
    assert fd.cost(.0001, 10, 30)[1] == pytest.approx(.09)  # 和 D06 进阶 01 的表一致
    assert fd.cost(-.0001, 5, 30)[0] == -fd.cost(.0001, 5, 30)[0]


def test_latest_halving_year_was_below_the_any_day_median():
    assert rc.HALVINGS["2024-04-19"][2] < rc.ANY_DAY["中位"] < rc.HALVINGS["2016-07-09"][2]


def test_etf_dwarfs_new_supply():
    assert rc.ibit_coins() == pytest.approx(909_000, rel=.001)
    assert rc.IBIT_ASSETS * .01 / (rc.PRICE * rc.NEW_COINS_PER_DAY) == pytest.approx(21, abs=1)


def test_high_funding_is_a_tail_warning_not_a_direction_signal():
    hi, mid = rc.FUNDING_NEXT["30% 以上"], rc.FUNDING_NEXT["10–30%"]
    assert hi[2] < .5 and hi[4] == min(v[4] for v in rc.FUNDING_NEXT.values()) and hi[4] < mid[4]


def test_reserve_effect_vanishes_in_next_window():
    same, nxt = rc.RESERVES["降 ≥1,000 亿，同一个 4 周"], rc.RESERVES["降 ≥1,000 亿，下一个 4 周"]
    assert same[2] > same[4] and nxt[2] < nxt[4]


def test_only_creation_brings_new_btc_into_the_trust():
    lg, held = ex.run()
    assert held == [500, 500, 550]
    assert all(lg.is_balanced(n) for n in ("投资者", "做市商", "ETF 信托", "老持币人"))


@pytest.mark.parametrize("mod", [mp, fd, rc, ex])
def test_scripts_run(mod, capsys):
    mod.main()
    assert "#" in capsys.readouterr().out
