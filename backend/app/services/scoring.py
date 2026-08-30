def clamp(value: float, low: float = 0, high: float = 100) -> float:
    return max(low, min(high, value))


def calculate_bite_score(*, temperature=70, wind=70, wave=70, pressure=70,
                         time=70, season=70, spot=70, current=70,
                         moon=60, historical=50) -> float:
    score = (
        temperature * .20 + wind * .15 + wave * .10 + pressure * .10 +
        time * .10 + season * .10 + spot * .10 + current * .05 +
        moon * .05 + historical * .05
    )
    return round(clamp(score), 2)
