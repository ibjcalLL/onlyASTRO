"""Structured D1/D9 comparison without unsupported compatibility verdicts."""
PLANETS=("sun","moon","mars","mercury","jupiter","venus","saturn")
def compare_partner_vargas(bride,groom):
    if not isinstance(bride,dict) or not isinstance(groom,dict): raise ValueError("both charts must be mappings")
    output={}
    for varga in ("d1","d9"):
        b,g=bride.get(varga),groom.get(varga)
        if b is None or g is None: output[varga]={"status":"not_assessed","comparisons":[]}; continue
        if not isinstance(b,dict) or not isinstance(g,dict): raise ValueError(f"{varga} placements must be mappings")
        rows=[]
        for planet in PLANETS:
            bp,gp=b.get(planet),g.get(planet)
            rows.append({"planet":planet,"bride":bp,"groom":gp,"status":"assessed" if bp is not None and gp is not None else "not_assessed","same_sign":bp==gp if bp is not None and gp is not None else None})
        output[varga]={"status":"assessed","comparisons":rows}
    return output
