def final_price(price, discount_pct):
    discounted = price * (1 - discount_pct / 100)
    return round(discounted * (1 - discount_pct / 100), 2)
