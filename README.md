# Menu engineering after app commission

Classifies delivery dishes into **Stars, Plough-horses, Puzzles and Dogs** using margin after commission, and suggests price changes.

## Run
    pip install pandas matplotlib
    python menu_engineering.py

It reads `menu_data.csv` and writes `output.txt`, `results.csv` and two charts into `screenshots/`.

## Data source (read this)
`menu_data.csv` is **sample data I made up** for 20 South Indian restaurant dishes (price in Rs, food cost, units per day). It is not from a real restaurant. Replace it with the client's real sales and cost sheet and run again.

## Method
1. Margin per unit = app price x (1 - 28% commission) - food cost.
2. Popular = share of units at least 70% of an equal share (the classic 70% rule, here 3.5%).
3. High margin = margin at or above the sales-weighted average (Rs 70.8).
4. Star = popular and high margin. Plough-horse = popular, low margin. Puzzle = high margin, not popular. Dog = neither.
5. Price change: for dishes below the margin cut, raise the price just enough to reach it, capped at +10% and rounded to Rs 5.

## Results
| Class | Dishes | What to do |
|---|---|---|
| Star (9) | Chicken Biryani, Butter Chicken, Chicken 65, Paneer Butter Masala, Veg Biryani, Chicken Fried Rice, Gobi Manchurian, Chicken Kothu Parotta, Veg Fried Rice | Keep price, feature at top of the app |
| Plough-horse (4) | Parotta, Garlic Naan, Lime Soda, Veg Meals Combo | Raise Rs 5-15, trim cost |
| Puzzle (3) | Mutton Biryani, Dal Tadka, Tandoori Chicken Half | Better photos, put in combos |
| Dog (4) | Prawn Masala, Fish Curry Meal, Mango Lassi, Gulab Jamun | Reprice, drop Prawn Masala if it still sells badly |

- **Prawn Masala loses money** after commission (Rs -2.6 per plate); the suggested price of Rs 460 gives Rs 26.2.
- Price changes add about **Rs 19,585 a month** (assuming 5% fewer units on repriced dishes).
- Own channels at 25% of orders save about **Rs 1,33,770 a month**. That is far bigger than the price changes, so the proposal puts own channels first.

## Limits
- Sample data, so the dish names in each class are illustrations, not findings.
- Commission is assumed flat 28%; real apps also charge for ads, GST on commission and discounts.
- The 5% volume loss and 8% own-channel cost are assumptions, not measured.
- Packaging cost and delivery discounts are ignored.

## Screenshots
`screenshots/1_menu_matrix.png` (matrix) and `screenshots/2_price_changes.png` (price table).

## If I used AI tools, what I checked myself
AI helped draft the code and documents. Tick only what you really did before submitting:
- [ ] I ran `menu_engineering.py` myself and got the same output.
- [ ] I recalculated 3 dishes by hand (price x 0.72 - cost).
- [ ] I checked that classes match the chart.
- [ ] I changed an assumption (for example commission to 25%) and saw the results move.

## What I would do differently next time
Use the client's real sales and cost data, and test price changes on one app for a few weeks before changing everything.
