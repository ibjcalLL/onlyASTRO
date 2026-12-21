"""Reproducibility metadata for Kundali calculations."""
import hashlib,json
FIELDS=("ephemeris_model","coordinate_frame","ayanamsa_model","time_scale_convention","house_system","dasha_year_convention")
def build_chart_provenance(methods,input_fingerprint_payload):
    if not isinstance(methods,dict): raise TypeError("methods must be a mapping")
    missing=[k for k in FIELDS if not isinstance(methods.get(k),str) or not methods[k].strip()]
    if missing: raise ValueError("missing calculation metadata: "+", ".join(missing))
    try: raw=json.dumps(input_fingerprint_payload,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode("utf-8")
    except (TypeError,ValueError) as exc: raise ValueError("fingerprint payload must be finite JSON data") from exc
    return {"schema_version":"1.0","methods":{k:methods[k].strip() for k in FIELDS},"input_sha256":hashlib.sha256(raw).hexdigest(),"personal_input_included":False}
