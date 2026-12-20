"""Verify exported artifacts against recorded size and SHA-256."""
import hashlib
def verify_manifest(path,manifest):
 if not isinstance(manifest,dict): return {"ok":False,"reason":"manifest must be a mapping"}
 try:
  with open(path,"rb") as stream: data=stream.read()
 except OSError as exc: return {"ok":False,"reason":f"artifact unavailable: {exc.__class__.__name__}"}
 digest=hashlib.sha256(data).hexdigest(); size=manifest.get("size_bytes"); expected=manifest.get("sha256")
 ok=isinstance(expected,str) and expected==digest and isinstance(size,int) and not isinstance(size,bool) and size==len(data)
 return {"ok":ok,"actual_sha256":digest,"actual_size_bytes":len(data)}
