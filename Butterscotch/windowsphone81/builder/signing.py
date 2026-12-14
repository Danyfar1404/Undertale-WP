"""Local certificate management and SDK-free signing using Windows APIs.

No certificate is installed in a trust store. Passwords are never written to
configuration, temporary files or command arguments. AGPL-3.0.
"""
from pathlib import Path
from datetime import datetime, timedelta, timezone
import ctypes as C
from ctypes import wintypes as W
import os
import shutil
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives.serialization import pkcs12
from cryptography.x509.oid import ExtendedKeyUsageOID


def publisher(package):
    with zipfile.ZipFile(package) as z:
        root = ET.fromstring(z.read('AppxManifest.xml'))
    return root.find('{http://schemas.microsoft.com/appx/2010/manifest}Identity').attrib['Publisher']


def create_certificate(path, password, subject):
    if Path(path).exists():
        raise FileExistsError('Certificate already exists. Reuse it instead of creating a new one: ' + str(path))
    if len(password) < 4:
        raise ValueError('Use a password with at least 4 characters.')
    if any(c in password for c in '\r\n\0'):
        raise ValueError('The password cannot contain line breaks or NUL.')
    name = x509.Name.from_rfc4514_string(subject)
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    now = datetime.now(timezone.utc)
    cert = (x509.CertificateBuilder().subject_name(name).issuer_name(name)
            .public_key(key.public_key()).serial_number(x509.random_serial_number())
            .not_valid_before(now - timedelta(minutes=5)).not_valid_after(now + timedelta(days=3650))
            .add_extension(x509.BasicConstraints(ca=False, path_length=None), critical=True)
            .add_extension(x509.KeyUsage(True, False, False, False, False, False, False, False, False), critical=True)
            .add_extension(x509.ExtendedKeyUsage([ExtendedKeyUsageOID.CODE_SIGNING]), critical=False)
            .add_extension(x509.SubjectKeyIdentifier.from_public_key(key.public_key()), critical=False)
            .add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(key.public_key()), critical=False)
            .sign(key, hashes.SHA256()))
    # Legacy PFX encryption is supported by older Windows certificate importers.
    encryption = (serialization.PrivateFormat.PKCS12.encryption_builder().kdf_rounds(50000)
                  .key_cert_algorithm(pkcs12.PBES.PBESv1SHA1And3KeyTripleDESCBC)
                  .hmac_hash(hashes.SHA1()).build(password.encode('utf-8')))
    data = pkcs12.serialize_key_and_certificates(b'Undertale WP local signing', key, cert, None, encryption)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as f:
        f.write(data)
    return cert


def load_certificate(path, password, subject):
    try:
        key, cert, chain = pkcs12.load_key_and_certificates(Path(path).read_bytes(), password.encode('utf-8'))
    except (ValueError, TypeError) as exc:
        raise ValueError('Cannot open PFX: check the password and certificate file.') from exc
    if key is None or cert is None:
        raise ValueError('The PFX must contain a certificate and its private key.')
    if cert.subject != x509.Name.from_rfc4514_string(subject):
        raise ValueError('The certificate subject must match the APPX Publisher: ' + subject)
    if not isinstance(key, rsa.RSAPrivateKey):
        raise ValueError('Use an RSA signing certificate for this Phone build.')
    now = datetime.now(timezone.utc)
    if not cert.not_valid_before_utc <= now <= cert.not_valid_after_utc:
        raise ValueError('The certificate is expired or not yet valid.')
    try:
        if ExtendedKeyUsageOID.CODE_SIGNING not in cert.extensions.get_extension_for_class(x509.ExtendedKeyUsage).value:
            raise ValueError('The certificate is not valid for code signing.')
    except x509.ExtensionNotFound:
        pass
    try:
        if not cert.extensions.get_extension_for_class(x509.KeyUsage).value.digital_signature:
            raise ValueError('The certificate does not permit digital signatures.')
    except x509.ExtensionNotFound:
        pass
    return key, cert, chain


def native_sign(package, pfx, password):
    """SignerSignEx2 with APPX SIP data, using an ephemeral PFX key store.

    Structures follow Microsoft's programmatic APPX signing documentation:
    https://learn.microsoft.com/windows/win32/appxpkg/how-to-programmatically-sign-a-package
    """
    if os.name != 'nt':
        raise OSError('Native APPX signing requires Windows 10 or 11.')
    ptr = C.c_void_p
    class Blob(C.Structure):
        _fields_ = [('size', W.DWORD), ('data', C.POINTER(C.c_ubyte))]
    class FileInfo(C.Structure):
        _fields_ = [('size', W.DWORD), ('name', W.LPCWSTR), ('handle', ptr)]
    class Subject(C.Structure):
        _fields_ = [('size', W.DWORD), ('index', C.POINTER(W.DWORD)), ('choice', W.DWORD), ('file', C.POINTER(FileInfo))]
    class StoreInfo(C.Structure):
        _fields_ = [('size', W.DWORD), ('cert', ptr), ('policy', W.DWORD), ('store', ptr)]
    class CertInfo(C.Structure):
        _fields_ = [('size', W.DWORD), ('choice', W.DWORD), ('info', C.POINTER(StoreInfo)), ('window', ptr)]
    class Signature(C.Structure):
        _fields_ = [('size', W.DWORD), ('hash', W.DWORD), ('choice', W.DWORD), ('authcode', ptr), ('auth', ptr), ('unauth', ptr)]
    class Params(C.Structure):
        _fields_ = [('flags', W.DWORD), ('subject', C.POINTER(Subject)), ('cert', C.POINTER(CertInfo)),
                    ('signature', C.POINTER(Signature)), ('provider', ptr), ('timestampFlags', W.DWORD),
                    ('algorithm', C.c_char_p), ('timestamp', W.LPCWSTR), ('attrs', ptr), ('sip', ptr),
                    ('context', C.POINTER(ptr)), ('policy', ptr), ('reserved', ptr)]
    class Sip(C.Structure):
        _fields_ = [('params', C.POINTER(Params)), ('state', ptr)]
    crypt = C.WinDLL('crypt32.dll', use_last_error=True)
    signer = C.WinDLL('mssign32.dll', use_last_error=True)
    ole = C.WinDLL('ole32.dll')
    ole.CoInitializeEx.argtypes = [ptr, W.DWORD]
    ole.CoInitializeEx.restype = C.c_long
    ole.CoUninitialize.argtypes = []
    ole.CoUninitialize.restype = None
    crypt.PFXImportCertStore.argtypes = [C.POINTER(Blob), W.LPCWSTR, W.DWORD]
    crypt.PFXImportCertStore.restype = ptr
    crypt.CertFindCertificateInStore.argtypes = [ptr, W.DWORD, W.DWORD, W.DWORD, ptr, ptr]
    crypt.CertFindCertificateInStore.restype = ptr
    crypt.CertFreeCertificateContext.argtypes = [ptr]
    crypt.CertCloseStore.argtypes = [ptr, W.DWORD]
    signer.SignerSignEx2.argtypes = [W.DWORD, C.POINTER(Subject), C.POINTER(CertInfo), C.POINTER(Signature),
                                   ptr, W.DWORD, C.c_char_p, W.LPCWSTR, ptr, ptr, C.POINTER(ptr), ptr, ptr]
    signer.SignerSignEx2.restype = C.c_long
    b = Path(pfx).read_bytes()
    buffer = (C.c_ubyte * len(b)).from_buffer_copy(b)
    blob = Blob(len(b), buffer)
    # PKCS12_NO_PERSIST_KEY prevents creating keys in the Windows user profile.
    store = crypt.PFXImportCertStore(C.byref(blob), password, 0x8000 | 0x200)
    if not store:
        raise C.WinError(C.get_last_error())
    # Locate the intended leaf certificate even when an imported PFX has a chain.
    key, leaf, chain = pkcs12.load_key_and_certificates(b, password.encode('utf-8'))
    digest = leaf.fingerprint(hashes.SHA1())
    hash_buffer = (C.c_ubyte * len(digest)).from_buffer_copy(digest)
    hash_blob = Blob(len(digest), hash_buffer)
    context = None
    sip = Sip()
    initialized = False
    try:
        initialized = ole.CoInitializeEx(None, 0) >= 0
        context = crypt.CertFindCertificateInStore(store, 0x10001, 0, 0x10000, C.byref(hash_blob), None)
        if not context:
            raise C.WinError(C.get_last_error())
        index = W.DWORD(0)
        file_info = FileInfo(C.sizeof(FileInfo), str(Path(package).resolve()), None)
        subject_info = Subject(C.sizeof(Subject), C.pointer(index), 1, C.pointer(file_info))
        store_info = StoreInfo(C.sizeof(StoreInfo), context, 8, store)
        cert_info = CertInfo(C.sizeof(CertInfo), 2, C.pointer(store_info), None)
        signature = Signature(C.sizeof(Signature), 0x800c, 0, None, None, None)
        params = Params()
        params.subject = C.pointer(subject_info)
        params.cert = C.pointer(cert_info)
        params.signature = C.pointer(signature)
        sip.params = C.pointer(params)
        params.sip = C.cast(C.pointer(sip), ptr)
        hr = signer.SignerSignEx2(params.flags, params.subject, params.cert, params.signature,
                                 None, 0, None, None, None, params.sip, None, None, None)
        if hr < 0:
            raise OSError('Windows APPX signing failed (HRESULT 0x%08X).' % (hr & 0xffffffff))
    finally:
        if sip.state:
            vtable = C.cast(sip.state, C.POINTER(C.POINTER(ptr))).contents
            C.WINFUNCTYPE(W.ULONG, ptr)(vtable[2])(sip.state)
        if context:
            crypt.CertFreeCertificateContext(context)
        crypt.CertCloseStore(store, 0)
        if initialized:
            ole.CoUninitialize()


def sign_package(unsigned, signed, pfx, password, cer=None):
    unsigned, signed, pfx = map(Path, (unsigned, signed, pfx))
    key, cert, chain = load_certificate(pfx, password, publisher(unsigned))
    cer = Path(cer) if cer else signed.with_suffix('.cer')
    public = cert.public_bytes(serialization.Encoding.DER)
    if signed.exists():
        raise FileExistsError('Signed output already exists: ' + str(signed))
    if cer.exists() and cer.read_bytes() != public:
        raise FileExistsError('A different public certificate already exists: ' + str(cer))
    signed.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='wp-sign-', dir=signed.parent) as tmp:
        work = Path(tmp) / 'package.appx'
        shutil.copyfile(unsigned, work)
        native_sign(work, pfx, password)
        with zipfile.ZipFile(work) as z:
            if z.testzip() is not None or not z.read('AppxSignature.p7x').startswith(b'PKCX'):
                raise ValueError('Signed APPX validation failed.')
        # Exclusive creation also works across Windows virtualized temp volumes.
        created = False
        try:
            with signed.open('xb') as dest, work.open('rb') as source:
                created = True
                shutil.copyfileobj(source, dest)
        except Exception:
            if created:
                signed.unlink(missing_ok=True)
            raise
    if not cer.exists():
        with cer.open('xb') as f:
            f.write(public)
    return signed, cer
