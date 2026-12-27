def test_initial_pantry_recipe_finding(page, numbers):
    """Test initial pantry state and recipe match results."""
    page.click("#find-recipes")
    cards = page.locator(".recipe-card")
    assert cards.count() > 0
    omelet_card = page.locator(".recipe-card", has_text="Classic Omelet")
    assert omelet_card.is_visible()
    score_text = omelet_card.locator(".match-score").inner_text()
    assert abs(numbers(score_text)[0] - 50.0) < 0.01
    matching_tags = omelet_card.locator(".tag-match")
    missing_tags = omelet_card.locator(".tag-missing")
    assert matching_tags.count() == 3
    assert missing_tags.count() == 3


def test_add_custom_ingredients(page, numbers):
    """Test adding custom ingredients via text input and enter key."""
    page.fill("#ingredient-input", "Garlic")
    page.click("#add-ingredient")
    page.fill("#ingredient-input", "Pasta")
    page.keyboard.press("Enter")
    pantry_text = page.locator("#pantry-list").inner_text()
    assert "Garlic" in pantry_text
    assert "Pasta" in pantry_text
    page.click("#find-recipes")
    pasta_card = page.locator(".recipe-card", has_text="Garlic Butter Pasta")
    assert pasta_card.is_visible()
    score = numbers(pasta_card.locator(".match-score").inner_text())[0]
    assert abs(score - 50.0) < 0.01


def test_quick_select_and_chip_removal(page, numbers):
    """Test adding ingredients via quick select buttons and removing them via chip remove button."""
    page.click("#quick-select button:has-text('Tomatoes')")
    assert "Tomatoes" in page.locator("#pantry-list").inner_text()
    cheese_chip = page.locator("#pantry-list .chip", has_text="Cheese")
    cheese_chip.locator(".remove").click()
    assert "Cheese" not in page.locator("#pantry-list").inner_text()


def test_clear_pantry_and_empty_state(page, numbers):
    """Test clearing the pantry and attempting to find recipes with an empty pantry."""
    page.click("#clear-pantry")
    assert "Your pantry is empty" in page.locator("#pantry-list").inner_text()
    page.click("#find-recipes")
    assert "Please add at least one ingredient" in page.locator("#results").inner_text()


def test_perfect_match_recipe(page, numbers):
    """Test achieving a 100% match recipe by providing all exact ingredients."""
    page.click("#clear-pantry")
    page.fill("#ingredient-input", "Bread")
    page.click("#add-ingredient")
    page.fill("#ingredient-input", "Cheese")
    page.click("#add-ingredient")
    page.fill("#ingredient-input", "Butter")
    page.click("#add-ingredient")
    page.click("#find-recipes")
    top_card = page.locator(".recipe-card").first
    assert "Grilled Cheese Sandwich" in top_card.inner_text()
    score = numbers(top_card.locator(".match-score").inner_text())[0]
    assert abs(score - 100.0) < 0.01
    missing_section = top_card.locator(".ingredient-section", has_text="Missing Ingredients")
    assert "None" in missing_section.inner_text()