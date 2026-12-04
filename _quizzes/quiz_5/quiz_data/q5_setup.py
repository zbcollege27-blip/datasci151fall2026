import numpy as np 
import pandas as pd 


##### Question A setup

def question_a():
    rng = np.random.default_rng()
    n_rows = 40

    wetland_species = ["Mallard", "Great Blue Heron", "Red-winged Blackbird", "Canada Goose", "Wood Duck"]
    forest_species = ["Northern Cardinal", "Carolina Wren", "Blue Jay", "Downy Woodpecker", "Tufted Titmouse"]

    def uncounted_entry():
        style = rng.choice(["X", "X", "many", "approx", "plus", "range", "comma"])
        v = int(rng.integers(5, 60))
        if style == "X":      return "X"
        if style == "many":   return "many"
        if style == "approx": return f"~{v}"
        if style == "plus":   return f"{v}+"
        if style == "range":  return f"{v}-{v + int(rng.integers(5, 15))}"
        return f"1,{int(rng.integers(0, 1000)):03d}"

    habitat = rng.choice(["wetland", "forest"], n_rows)
    while min((habitat == "wetland").sum(), (habitat == "forest").sum()) < 15:
        habitat = rng.choice(["wetland", "forest"], n_rows)

    species = [str(rng.choice(wetland_species if h == "wetland" else forest_species)) for h in habitat]

    # Start with every entry uncounted, then make roughly 40% of each habitat's rows exact counts
    obs_count = [uncounted_entry() for _ in range(n_rows)]
    for h in ["wetland", "forest"]:
        idx = np.where(habitat == h)[0]
        k = max(5, int(0.4 * len(idx)))
        for i in rng.choice(idx, k, replace=False):
            obs_count[i] = str(int(rng.integers(1, 40)))

    checklist = pd.DataFrame({
        "checklist_id": [f"C{i:02d}" for i in range(1, n_rows + 1)],
        "habitat": habitat,
        "species": species,
        "obs_count": obs_count,
    })
    return checklist


##### Question B setup

def question_b():
    formal_names = ["United Mexican States", "Republic of China", "People's Republic of China", "Hellenic Republic"]
    informal_names = ["Mexico", "Taiwan", "China", "Greece"]
    rng = np.random.default_rng()
    n_rows = 30


    other_countries = ["Canada", "Brazil", "Japan", "Kenya", "India", "France", "Australia"]
    country = list(formal_names) + list(informal_names)
    for _ in range(n_rows - len(country)):
        if rng.random() < 0.15:
            country.append(str(rng.choice(formal_names)))
        else:
            country.append(str(rng.choice(informal_names + other_countries)))
    rng.shuffle(country)

    number_words = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight",
                    "nine", "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen",
                    "sixteen", "seventeen", "eighteen", "nineteen", "twenty"]

    def messy_size(v, style):
        if style == "word":  return number_words[v]
        if style == "paren": return f"({v})"
        return f"{v} people"

    pairs = []
    while len(pairs) < 5:
        v = int(rng.integers(2, 21))
        s = messy_size(v, rng.choice(["word", "paren", "unit"]))
        if s not in [p[0] for p in pairs]:
            pairs.append((s, v))

    group_size = [str(int(x)) for x in rng.integers(2, 21, n_rows)]
    bad_idx = rng.choice(n_rows, 9, replace=False)
    bad_vals = pairs + [pairs[int(k)] for k in rng.choice(5, 4)]
    for i, (s, v) in zip(bad_idx, bad_vals):
        group_size[i] = s

    order = rng.permutation(5)
    corrupted    = [pairs[k][0] for k in order]
    replacements = [pairs[k][1] for k in order]

    tours = pd.DataFrame({
        "tour_id": [f"G{i:02d}" for i in range(1, n_rows + 1)],
        "country": country,
        "group_size": group_size,
    })
    return tours, corrupted, replacements


#### Question C setup

def question_c():
    rng = np.random.default_rng()
    n_rows = 40

    def generate_income():
        typical_size = rng.uniform(2, 5)                    
        magnitude = np.minimum(np.exp(rng.normal(typical_size, 2.5, n_rows)), 150_000)
        sign = np.where(rng.random(n_rows) < 0.3, -1, 1)     
        income = np.round(sign * magnitude, 1)

        special = rng.choice(n_rows, 4, replace=False)
        income[special[0]] = 0.0
        income[special[1]] = 100.0
        income[special[2]] = 0.0
        income[special[3]] = 100.0
        return income

    net_income = generate_income()
    while not ((net_income < 0).any() and (net_income > 100).any()):
        net_income = generate_income()

    letters = np.array(list("ABCDEFGHIJKLMNOPQRSTUVWXYZ"))
    tickers = set()
    while len(tickers) < n_rows:
        tickers.add("".join(rng.choice(letters, int(rng.integers(3, 5)))))

    companies = pd.DataFrame({
        "ticker": sorted(tickers),
        "sector": rng.choice(["Tech", "Retail", "Energy", "Healthcare", "Finance"], n_rows),
        "net_income": net_income,
    })
    return companies


##### Question D setup

def question_d():
    rng = np.random.default_rng()

    divers = ["Alvarez", "Brooks", "Chen", "Dubois", "Eriksen", "Fofana", "Garcia", "Haddad"]

    def panel_scores(skill, n_judges):
        raw = skill + rng.normal(0, 0.8, n_judges)
        return list(np.clip(np.round(raw * 2) / 2, 0, 10))

    rows = []
    for d in divers:
        n_judges = int(rng.choice([5, 7]))
        scores = panel_scores(rng.uniform(4.5, 9), n_judges)
        while len(set(scores)) < 3:              
            scores = panel_scores(rng.uniform(4.5, 9), n_judges)
        for j, s in enumerate(scores, start=1):
            rows.append((d, f"Judge {j}", float(s)))

    tie_hi, tie_lo = rng.choice(len(divers), 2, replace=False)
    for target, pick in [(divers[tie_hi], max), (divers[tie_lo], min)]:
        idx = [i for i, r in enumerate(rows) if r[0] == target]
        extreme = pick(rows[i][2] for i in idx)
        others = [i for i in idx if rows[i][2] != extreme]
        copy_to = others[int(rng.integers(len(others)))]
        rows[copy_to] = (rows[copy_to][0], rows[copy_to][1], extreme)

    scores = pd.DataFrame(rows, columns=["diver", "judge", "score"])
    scores = scores.sample(frac=1, random_state=int(rng.integers(1_000_000))).reset_index(drop=True)
    return scores