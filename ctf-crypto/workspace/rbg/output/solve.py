from gmpy2 import invert

# Output values
N = 9288011389664837847963670837039196937548434573294469245501561784245642854634445047

with open('/workspace/rbg/rbg/output.txt') as f:
    lines = f.readlines()

cs = [int(l.strip()) for l in lines[1:]]

# N = p * q (factored via FactorDB)
p = 87569276771316598432602743640004330672211
q = 106064726489863337434900206767547070156877
assert p * q == N

phi = (p - 1) * (q - 1)

# LCG: e_{i+1} = 3*e_i + 1337 mod N
# c_i = m^(e_i) mod N
# => c_{i+1} = c_i^3 * m^1337 mod N
# => K = m^1337 = c_{i+1} * c_i^(-3) mod N (constant for all i)

K = cs[1] * pow(pow(cs[0], 3, N), -1, N) % N
print(f"K = m^1337 mod N = {K}")

# Verify K is consistent
for i in range(len(cs) - 1):
    Ki = cs[i+1] * pow(pow(cs[i], 3, N), -1, N) % N
    assert Ki == K, f"K inconsistent at i={i}"
print("K verified consistent across all pairs")

# Recover m: K = m^1337 mod N
# d = 1337^(-1) mod phi(N)
d = int(invert(1337, phi))
m = pow(K, d, N)
print(f"m = {m}")
flag = m.to_bytes((m.bit_length() + 7) // 8, 'big')
print(f"Flag: {flag.decode()}")
