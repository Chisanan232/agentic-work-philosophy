def final_price(price, discount_pct):
    return round(price * (1 - discount_pct / 100), 2)
