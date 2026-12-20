"""Remove direct identifiers and secrets from persisted report-history payloads."""
SENSITIVE_KEYS=frozenset({"password","token","access_token","refresh_token","authorization","birth_time","birthplace","latitude","longitude","palm_photo","photo_path","image_path","raw_image","email","phone"})
def sanitize_history_value(value):
 if isinstance(value,dict): return {k:sanitize_history_value(v) for k,v in value.items() if str(k).strip().lower() not in SENSITIVE_KEYS}
 if isinstance(value,list): return [sanitize_history_value(v) for v in value]
 if isinstance(value,tuple): return tuple(sanitize_history_value(v) for v in value)
 return value
def history_is_sanitized(value):
 if isinstance(value,dict): return all(str(k).strip().lower() not in SENSITIVE_KEYS and history_is_sanitized(v) for k,v in value.items())
 if isinstance(value,(list,tuple)): return all(history_is_sanitized(v) for v in value)
 return True
