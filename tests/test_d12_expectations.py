"""D12：讲义里引用的概率加权、方向判定、拥挤度和财报统计。"""

import pytest

from scenarios import d12_crowding as cr, d12_expectations as xp, d12_extras as ex, d12_real_cases as rc
from tools.pricing import expectation_surprise


def test_more_certainty_means_smaller_reward_and_bigger_loss():
    a, b = xp.moves(xp.CASES["半信半疑"]), xp.moves(xp.CASES["几乎认定会好"])
    assert xp.price(xp.CASES["比较乐观"]) == pytest.approx(20.4)
    assert a["好"] == pytest.approx(.333, abs=.001) and b["好"] == pytest.approx(.053, abs=.001)
    assert b["差"] < a["差"] < 0
    with pytest.raises(ValueError):
        xp.price([("好", .5, 1.0)])


def test_good_but_not_great_news_falls():
    assert xp.price(xp.THREE) == pytest.approx(24.5)
    assert xp.moves(xp.THREE)["好"] == pytest.approx(-.102, abs=.001)


def test_direction_flips_the_verdict_for_cpi():
    """旧讲义的错误：CPI 按「越高越好」判，会把利空出尽判成利好兑现。"""
    right = expectation_surprise(3.4, 3.3, 3.6, higher_is_better=False)["regime"]
    wrong = expectation_surprise(3.4, 3.3, 3.6)["regime"]
    assert str(right).startswith("名义利空但好于悲观定价") and str(wrong).startswith("名义利好但低于抢跑预期")


def test_crowding_has_a_tipping_point():
    assert cr.cascade(0)[0] == pytest.approx(.03)
    assert cr.cascade(9)[0] == pytest.approx(.039) and cr.cascade(10)[0] == pytest.approx(.13)
    assert cr.cascade(12)[1] == 10


def test_earnings_facts():
    assert sum(v[0] for v in rc.EARNINGS.values()) == 302
    assert sum(v[0] for v in rc.RUNUP.values()) == rc.EARNINGS["超预期"][0]
    assert rc.NVDA_STREAK[0] == rc.NVDA_STREAK[1] + rc.NVDA_STREAK[2]
    shares = [v[1] for v in rc.RUNUP.values()]
    assert max(shares) - min(shares) < .1


def test_futures_implied_probability():
    assert ex.cut_probability(95.86) == pytest.approx(0, abs=1e-6)
    assert ex.cut_probability(95.985) == pytest.approx(1, abs=1e-6)


@pytest.mark.parametrize("mod", [xp, cr, rc, ex])
def test_scripts_run(mod, capsys):
    mod.main()
    assert "###" in capsys.readouterr().out
