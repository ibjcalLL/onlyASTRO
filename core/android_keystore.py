"""Android Keystore-backed AES-256-GCM encryption for private app data.

Keys are generated inside AndroidKeyStore and are non-exportable. This module
fails closed when Android Keystore is unavailable; it never falls back to a
plaintext or app-file key on Android.
"""
import base64
import json

KEY_ALIAS = "org.jyotisangam.report-history.v1"
AAD = b"JyotiSangam:report-history:v1"


def _android_classes():
    from jnius import autoclass, cast
    from jnius import JavaException
    return autoclass, cast, JavaException


def _keystore(autoclass):
    store = autoclass("java.security.KeyStore").getInstance("AndroidKeyStore")
    store.load(None)
    return store


def _get_or_create_key(autoclass, store):
    if store.containsAlias(KEY_ALIAS):
        return store.getKey(KEY_ALIAS, None)
    KeyProperties = autoclass("android.security.keystore.KeyProperties")
    KeyGenerator = autoclass("javax.crypto.KeyGenerator")
    Builder = autoclass("android.security.keystore.KeyGenParameterSpec$Builder")
    flags = (KeyProperties.PURPOSE_ENCRYPT | KeyProperties.PURPOSE_DECRYPT)
    builder = Builder(KEY_ALIAS, flags)
    builder.setBlockModes(["GCM"])
    builder.setEncryptionPaddings(["NoPadding"])
    builder.setRandomizedEncryptionRequired(True)
    generator = KeyGenerator.getInstance("AES", "AndroidKeyStore")
    generator.init(builder.build())
    return generator.generateKey()


def encrypt(plaintext):
    """Return a versioned authenticated envelope; never export the AES key."""
    if not isinstance(plaintext, (bytes, bytearray)):
        raise TypeError("Plaintext must be bytes.")
    autoclass, _, _ = _android_classes()
    JavaString = autoclass("java.lang.String")
    Cipher = autoclass("javax.crypto.Cipher")
    Base64 = autoclass("android.util.Base64")
    store = _keystore(autoclass)
    key = _get_or_create_key(autoclass, store)
    cipher = Cipher.getInstance("AES/GCM/NoPadding")
    cipher.init(Cipher.ENCRYPT_MODE, key)
    aad = JavaString(AAD.decode("ascii")).getBytes("UTF-8")
    cipher.updateAAD(aad)
    plain = JavaString(bytes(plaintext).decode("UTF-8")).getBytes("UTF-8")
    encrypted = cipher.doFinal(plain)
    encoder = Base64.encodeToString
    iv_text = encoder(cipher.getIV(), Base64.NO_WRAP)
    data_text = encoder(encrypted, Base64.NO_WRAP)
    envelope = {"version": 1, "algorithm": "AES-256-GCM",
                "key_alias": KEY_ALIAS, "iv": str(iv_text),
                "ciphertext": str(data_text)}
    return b"JSGH1\n" + json.dumps(envelope, separators=(",", ":")).encode("utf-8")


def decrypt(payload):
    """Authenticate and decrypt a versioned envelope using Android Keystore."""
    if not isinstance(payload, (bytes, bytearray)) or not bytes(payload).startswith(b"JSGH1\n"):
        raise ValueError("Encrypted report-history envelope is invalid.")
    try:
        envelope = json.loads(bytes(payload)[6:].decode("utf-8"))
        if (not isinstance(envelope, dict) or envelope.get("version") != 1
                or envelope.get("algorithm") != "AES-256-GCM"
                or envelope.get("key_alias") != KEY_ALIAS):
            raise ValueError("Unsupported encrypted report-history envelope.")
        autoclass, _, _ = _android_classes()
        JavaString = autoclass("java.lang.String")
        Cipher = autoclass("javax.crypto.Cipher")
        Base64 = autoclass("android.util.Base64")
        store = _keystore(autoclass)
        if not store.containsAlias(KEY_ALIAS):
            raise ValueError("Android Keystore key is missing; history cannot be decrypted.")
        key = store.getKey(KEY_ALIAS, None)
        cipher = Cipher.getInstance("AES/GCM/NoPadding")
        iv = Base64.decode(envelope["iv"], Base64.NO_WRAP)
        ciphertext = Base64.decode(envelope["ciphertext"], Base64.NO_WRAP)
        GCM = autoclass("javax.crypto.spec.GCMParameterSpec")
        cipher.init(Cipher.DECRYPT_MODE, key, GCM(128, iv))
        aad = JavaString(AAD.decode("ascii")).getBytes("UTF-8")
        cipher.updateAAD(aad)
        clear = cipher.doFinal(ciphertext)
        return str(JavaString(clear, "UTF-8").toString()).encode("utf-8")
    except ValueError:
        raise
    except Exception as exc:
        raise ValueError("Encrypted report history failed authentication or decryption.") from exc


def delete_key():
    """Delete the non-exportable history key, cryptographically revoking old data."""
    autoclass, _, _ = _android_classes()
    store = _keystore(autoclass)
    if store.containsAlias(KEY_ALIAS):
        store.deleteEntry(KEY_ALIAS)
        return True
    return False
