from decimal import Decimal, ROUND_HALF_UP

def format_currency_inr(amount: float | Decimal) -> str:
    if amount is None:
        return "₹0.00"
    dec_val = Decimal(str(amount)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    s = f"{dec_val:.2f}"
    parts = s.split('.')
    integer_part = parts[0]
    decimal_part = parts[1]

    is_negative = integer_part.startswith('-')
    if is_negative:
        integer_part = integer_part[1:]

    if len(integer_part) <= 3:
        formatted_int = integer_part
    else:
        last_three = integer_part[-3:]
        remaining = integer_part[:-3]
        formatted_remaining = ""
        for i, char in enumerate(reversed(remaining)):
            if i > 0 and i % 2 == 0:
                formatted_remaining = ',' + formatted_remaining
            formatted_remaining = char + formatted_remaining
        formatted_int = formatted_remaining + ',' + last_three

    prefix = "-₹" if is_negative else "₹"
    return f"{prefix}{formatted_int}.{decimal_part}"

def round_amount(amount: float | Decimal | str) -> Decimal:
    if amount is None:
        return Decimal('0.00')
    return Decimal(str(amount)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
