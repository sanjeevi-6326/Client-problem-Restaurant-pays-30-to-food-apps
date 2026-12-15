"""Menu engineering for delivery items after app commission (sample data, see README)."""
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

COMMISSION = 0.28        # assumed: middle of the 25-30% range in the brief
ORDERS_PER_DAY = 150     # from the brief
DAYS = 30
OWN_CHANNEL_COST = 0.08  # assumed: 2% payment + 6% loyalty/discounts
SHIFT_TARGET = 0.25      # target from the brief
MAX_RISE = 0.10          # never raise a price by more than 10% in one go
VOLUME_LOSS = 0.05       # assume 5% fewer units on repriced items

df = pd.read_csv("menu_data.csv")
df["net_per_unit"] = df.app_price * (1 - COMMISSION)
df["cm"] = df.net_per_unit - df.food_cost                 # contribution margin per unit
df["share"] = df.units_per_day / df.units_per_day.sum()
df["month_cm"] = df.cm * df.units_per_day * DAYS

pop_cut = 0.7 / len(df)                                    # classic 70% rule
cm_cut = (df.cm * df.units_per_day).sum() / df.units_per_day.sum()  # weighted average
df["popular"] = df.share >= pop_cut
df["high_margin"] = df.cm >= cm_cut
names = {(True, True): "Star", (True, False): "Plough-horse",
         (False, True): "Puzzle", (False, False): "Dog"}
df["class"] = [names[(p, m)] for p, m in zip(df.popular, df.high_margin)]

# price change: only for items below the margin cut, capped at +10%, rounded to Rs 5
needed = (df.food_cost + cm_cut) / (1 - COMMISSION)
rise = ((needed - df.app_price).clip(lower=0, upper=df.app_price * MAX_RISE) / 5).round() * 5
df["new_price"] = df.app_price + rise.where(~df.high_margin, 0)
df["new_cm"] = df.new_price * (1 - COMMISSION) - df.food_cost
changed = df.new_price > df.app_price
df["new_units"] = df.units_per_day * (1 - VOLUME_LOSS * changed)
df["new_month_cm"] = df.new_cm * df.new_units * DAYS
df["action"] = df["class"].map({
    "Star": "Keep price, protect quality, feature on top of app",
    "Plough-horse": "Raise price a little, trim portion or cost",
    "Puzzle": "Better photo, bundle in combo, show higher in app",
    "Dog": "Reprice, or drop if still negative"})
df.loc[df.cm < 0, "action"] = "LOSES MONEY after commission: reprice or remove"

units_total = df.units_per_day.sum()
aov = (df.app_price * df.units_per_day).sum() / ORDERS_PER_DAY
monthly_sales = aov * ORDERS_PER_DAY * DAYS
monthly_commission = monthly_sales * COMMISSION
shift_orders = ORDERS_PER_DAY * SHIFT_TARGET
saving = shift_orders * DAYS * aov * (COMMISSION - OWN_CHANNEL_COST)

print(f"Items per order: {units_total / ORDERS_PER_DAY:.2f}   Average order value: Rs {aov:.0f}")
print(f"Monthly delivery sales: Rs {monthly_sales:,.0f}")
print(f"Monthly commission at {COMMISSION:.0%}: Rs {monthly_commission:,.0f}")
print(f"Weighted average margin per unit after commission: Rs {cm_cut:.1f}; popularity cut {pop_cut:.1%}")
print(f"Items losing money after commission: {', '.join(df.loc[df.cm < 0, 'item']) or 'none'}")
print(f"Monthly margin now: Rs {df.month_cm.sum():,.0f}  after price changes: Rs {df.new_month_cm.sum():,.0f}"
      f"  gain: Rs {df.new_month_cm.sum() - df.month_cm.sum():,.0f}")
print(f"Own channel at {SHIFT_TARGET:.0%} of orders ({shift_orders:.1f}/day) saves about Rs {saving:,.0f} a month")
print()
print(df["class"].value_counts().to_string())
cols = ["item", "class", "app_price", "new_price", "cm", "new_cm", "units_per_day", "action"]
print(df.sort_values(["class", "cm"])[cols].round(1).to_string(index=False))
df.round(2).to_csv("results.csv", index=False)

colors = {"Star": "#16a34a", "Plough-horse": "#f59e0b", "Puzzle": "#2563eb", "Dog": "#dc2626"}
fig, ax = plt.subplots(figsize=(10, 6.5))
for c, g in df.groupby("class"):
    ax.scatter(g.units_per_day, g.cm, s=90, color=colors[c], label=c)
for _, r in df.iterrows():
    ax.annotate(r["item"], (r.units_per_day, r.cm), fontsize=7.5, xytext=(5, 4), textcoords="offset points")
ax.axvline(pop_cut * units_total, color="grey", ls="--"); ax.axhline(cm_cut, color="grey", ls="--")
ax.axhline(0, color="black", lw=0.8)
ax.set_xlabel("Units sold per day (popularity)"); ax.set_ylabel("Margin per unit after commission (Rs)")
ax.set_title("Menu engineering matrix (sample data, 28% commission)")
ax.legend()
plt.tight_layout(); plt.savefig("screenshots/1_menu_matrix.png", dpi=150)

top = df.sort_values("cm")[["item", "class", "app_price", "new_price", "cm", "new_cm"]].round(1)
fig, ax = plt.subplots(figsize=(10, 7)); ax.axis("off")
t = ax.table(cellText=top.values, colLabels=["Item", "Class", "Price now", "New price", "Margin now", "Margin new"],
             loc="center", cellLoc="center")
t.auto_set_font_size(False); t.set_fontsize(9); t.scale(1, 1.4)
ax.set_title("Price changes (margin = Rs per unit after commission and food cost)")
plt.tight_layout(); plt.savefig("screenshots/2_price_changes.png", dpi=150)
