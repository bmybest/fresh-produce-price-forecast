"""Shared settings for all notebooks."""

# Products, written as the price source writes them (Thai).
# Talad Si Mueang lists two kale products: คะน้าต้น (whole plant) and คะน้ายอด (tips).
# แขนงคะน้า (kale shoots) is a different vegetable with its own price and can be added here.
PRODUCTS = ["คะน้าต้น", "คะน้ายอด"]

# English names, used for plot labels only (the default plot font has no Thai glyphs).
PRODUCT_EN = {"คะน้าต้น": "kale (whole)", "คะน้ายอด": "kale tips", "แขนงคะน้า": "kale shoots"}
PROVINCE_EN = {"กาญจนบุรี": "Kanchanaburi", "ราชบุรี": "Ratchaburi"}

# Province of the price source. Talad Si Mueang is the central market of Ratchaburi.
FOCUS_PROVINCES = ["ราชบุรี"]

# Weather points (latitude, longitude): city centres of the two provinces
# whose growing conditions may affect prices at the Ratchaburi market.
PLACES = {
    "kanchanaburi": (14.0228, 99.5328),
    "ratchaburi": (13.5282, 99.8134),
}

# Forecast horizon in days (target: 45-50 days ahead).
HORIZON_DAYS = 47
