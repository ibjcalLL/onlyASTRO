"""Atomic report artifact writes with safe bundle filenames."""
import os,tempfile
def atomic_write_bytes(path,data):
 if not isinstance(data,(bytes,bytearray,memoryview)): raise TypeError("data must be bytes-like")
 target=os.path.abspath(os.fspath(path)); parent=os.path.dirname(target); os.makedirs(parent,exist_ok=True)
 fd,tmp=tempfile.mkstemp(prefix=".report-",suffix=".tmp",dir=parent)
 try:
  with os.fdopen(fd,"wb") as stream:
   stream.write(bytes(data)); stream.flush(); os.fsync(stream.fileno())
  os.replace(tmp,target)
 except Exception:
  try: os.unlink(tmp)
  except OSError: pass
  raise
 return target
def write_export_bundle(directory,files):
 if not isinstance(files,dict) or not files: raise ValueError("files must be a non-empty mapping")
 root=os.path.abspath(os.fspath(directory))
 # Validate the complete bundle before publishing any member.
 prepared=[]
 for name,data in files.items():
  if not isinstance(name,str) or not name or os.path.basename(name)!=name or name in (".",".."):
   raise ValueError("bundle filenames must be simple names")
  if not isinstance(data,(bytes,bytearray,memoryview)):
   raise TypeError("bundle contents must be bytes-like")
  prepared.append((name,bytes(data)))
 written=[]
 for name,data in prepared:
  written.append(atomic_write_bytes(os.path.join(root,name),data))
 return tuple(written)
