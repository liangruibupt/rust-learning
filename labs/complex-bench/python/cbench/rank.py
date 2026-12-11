"""阶段 3：按整数得分排名；得分相同按客户 id 升序，保证确定性。"""


def rank(customers, cfg):
    scored = [(c[5] * cfg.w_rev + c[4] * cfg.w_ord + c[6] * cfg.w_sku, c) for c in customers]
    scored.sort(key=lambda sc: (-sc[0], sc[1][0]))
    return scored
