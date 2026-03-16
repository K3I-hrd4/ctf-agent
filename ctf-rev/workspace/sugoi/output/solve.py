from Crypto.Cipher import AES

# Extracted from binary .rodata
# key at 0x3230 (16 bytes, AES-128)
key = bytes.fromhex("0f1571c947d9e8590cb7add6af7f6798")

# ciphertext at 0x3240 (32 bytes = 2 AES blocks)
ct = bytes.fromhex(
    "ae3d106cb482108b9f7ac901ae97a2b0"
    "402f4aa5d62b423ccc7ebfa414838333"
)

# Binary uses raw AES block decryption (ECB-like, no IV)
cipher = AES.new(key, AES.MODE_ECB)
flag = cipher.decrypt(ct)
print("Flag:", flag.decode())
