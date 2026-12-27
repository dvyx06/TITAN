def test_initial_recommendation_loaded(page, numbers):
    """Check that initial outfit recommendations and match score are displayed on page load."""
    score_text = page.inner_text("#match-score")
    score_nums = numbers(score_text)
    assert len(score_nums) == 1
    assert 75 <= score_nums[0] <= 100
    assert page.inner_text("#outfit-top") != "--"


def test_invalid_temperature_validation(page):
    """Check that an invalid temperature input displays an error message."""
    page.fill("#temperature", "")
    page.click("#suggest-btn")
    assert page.is_visible("#temp-error")


def test_cold_temperature_recommendation(page):
    """Check that cold temperatures trigger warm outerwear and accessories."""
    page.select_option("#weather", "cold")
    page.fill("#temperature", "5")
    page.click("#suggest-btn")
    outerwear = page.inner_text("#outfit-outerwear")
    accessories = page.inner_text("#outfit-accessories")
    assert any(word in outerwear for word in ["Jacket", "Coat", "Parka", "Overcoat"])
    assert "Scarf" in accessories


def test_rainy_weather_recommendation(page):
    """Check that rainy weather with mild temperature suggests rain gear and an umbrella."""
    page.select_option("#weather", "rainy")
    page.fill("#temperature", "22")
    page.click("#suggest-btn")
    outerwear = page.inner_text("#outfit-outerwear")
    accessories = page.inner_text("#outfit-accessories")
    tip = page.inner_text("#outfit-tip")
    assert "Rain" in outerwear or "Waterproof" in outerwear
    assert "Umbrella" in accessories
    assert "water-resistant" in tip.lower()


def test_workout_sporty_selection(page):
    """Check outfit output updates when selecting workout event and sporty style."""
    page.select_option("#event", "workout")
    page.select_option("#style", "sporty")
    page.select_option("#color", "vibrant")
    page.click("#suggest-btn")
    top = page.inner_text("#outfit-top")
    accessories = page.inner_text("#outfit-accessories")
    assert "Pop-color" in top
    assert "Fitness Tracker" in accessories or "Water Bottle" in accessories