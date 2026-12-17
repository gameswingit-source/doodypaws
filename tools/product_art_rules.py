"""Which generic illustration each product gets (first matching rule wins). Used by build.py."""
import re

RULES = [
    ("treats", r"training (treats|rewards|dog treats)|puppy naturals|trainers|blue bits"),
    ("comb", r"flea comb"),
    ("cup", r"measuring cup"),
    ("sachets", r"fortiflora"),
    ("spot-cleaner", r"little green|spotclean|cleanslate|portable spot cleaner|carpet cleaner"),
    ("handle-bags", r"handle bags|hand armor"),
    ("station", r"station|dispenser box|junior bag dispenser"),
    ("dispenser", r"dispenser|bag holder|stash bag|pack out bag"),
    ("bags", r"poop bags|waste bags|countdown rolls"),
    ("jaw-scooper", r"jawz|gogo stik"),
    ("scooper", r"scooper|rake|spade"),
    ("pail", r"genie pail"),
    ("trash-can", r"gallon|garbage bin|trash can"),
    ("digester", r"dooley|digester|worm farm"),
    ("ear-bottle", r"\bear\b|\botic\b|micellar|flush"),
    ("shampoo", r"shampoo"),
    ("wipes", r"wipes"),
    ("spray", r"spray|stain|odor|cleaner|formula|remover"),
    ("oil", r"omega|fish oil|salmon"),
    ("capsules", r"capsules|softgels|tablets|visbiome"),
    ("chews", r"chews|bites|soft chew"),
    ("can", r"puree|pure pumpkin|canned|entree|pumpkin patch"),
    ("tub", r"powder|psyllium|supplement|pumpkin plus|perfect poop"),
    ("diaper", r"diaper|wrap|belly band|liners"),
    ("potty", r"pet loo|litter pan|pad holder"),
    ("pads", r"pee pad|pawtect|performance pads"),
    ("pen", r"exercise pen"),
    ("bed", r"crate pad|bed\b(?! ramp)|kuranda"),
    ("ramp", r"ramp"),
    ("crate", r"crate|kennel"),
    ("food-bag", r"dry dog food"),
    ("harness", r"harness|gingerlead"),
    ("boots", r"boots|toegrips"),
    ("cone", r"cone|e-collar"),
    ("flea", r"flea|tick"),
    ("muzzle", r"muzzle"),
    ("bowl", r"slo bowl|feeder"),
    ("litter-box", r"litter box"),
    ("bells", r"bells"),
    ("fountain", r"fountain"),
    ("trimmer", r"trimmer"),
    ("lawn", r"seed|patch|patcher"),
    ("rug", r"rug"),
    ("balm", r"soother|balm"),
]


def art_for(name):
    n = name.lower()
    for art, pat in RULES:
        if re.search(pat, n):
            return art
    return None
