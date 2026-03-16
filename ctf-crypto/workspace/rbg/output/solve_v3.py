from math import gcd

N = 9288011389664837847963670837039196937548434573294469245501561784245642854634445047
p = 87569276771316598432602743640004330672211
q = 106064726489863337434900206767547070156877
assert p * q == N

phi = (p - 1) * (q - 1)

# Compute lambda(N) = lcm(p-1, q-1)
lam = (p - 1) * (q - 1) // gcd(p - 1, q - 1)
print(f"phi(N) = {phi}")
print(f"lambda(N) = {lam}")
print(f"phi/lambda = {phi // lam}")

# N mod lambda(N)
N_mod_lam = N % lam
print(f"N mod lambda(N) = {N_mod_lam}")
print(f"p+q-1 = {p+q-1}")

# The three distinct K values (K_i = m^(1337 - k_i*N))
K_vals = [
    4338409396259243124954126338321504157711175696720857019634167574373142362617572684,  # K_val_0
    8269976479166655137136088980193760359457801416596958728177706825763896558964823731,  # K_val_1
    7733673325827585072641081027528249224367884527365318542821611960778806839689245347,  # K_val_2
]

# For each possible k-value (0,1,2), compute the effective group exponent mod lambda
# and check its gcd with lambda
for k in range(3):
    exp_int = 1337 - k * N
    exp_mod = exp_int % lam
    g = gcd(exp_mod, lam)
    print(f"k={k}: (1337 - {k}*N) mod lambda = {exp_mod}, gcd with lambda = {g}")

print()
print("=== Bezout approach: try all 6 (Va, Vb) pairs ===")
print("Assume Va = m^1337, Vb = m^(1337-N), so m^N = Va/Vb")
print("Then m = Va^a * (Va/Vb)^b where 1337*a + N*b = 1")
print()

# Bezout: 1337*a + N*b = 1
# a = pow(1337, -1, N) gives 1337*a ≡ 1 (mod N), so 1337*a = 1 + k*N for some k
a = pow(1337, -1, N)
assert (1337 * a) % N == 1
b_num = 1 - 1337 * a
assert b_num % N == 0
b = b_num // N
print(f"a = pow(1337,-1,N) = {a}")
print(f"b = (1 - 1337*a)/N = {b}")
print(f"Verify: 1337*{a} + {N}*{b} = {1337*a + N*b}")

print()

for i in range(3):
    for j in range(3):
        if i == j:
            continue
        Va = K_vals[i]  # assumed m^1337
        Vb = K_vals[j]  # assumed m^(1337-N)

        # m^N = Va / Vb
        mN = Va * pow(Vb, -1, N) % N

        # m = Va^a * mN^b  (where 1337*a + N*b = 1 as integers)
        Va_a = pow(Va, a, N)
        mN_b = pow(mN, b, N)  # b is negative, Python handles this
        m = Va_a * mN_b % N

        bits = m.bit_length()
        m_bytes = m.to_bytes((bits + 7) // 8, 'big')

        # Check
        check = pow(m, 1337, N)
        verified = (check == Va)

        try:
            s = m_bytes.decode('ascii')
            is_printable = all(32 <= ord(c) < 127 for c in s)
        except Exception:
            is_printable = False
            s = repr(m_bytes[:30])

        if is_printable or verified:
            print(f"Va=K[{i}], Vb=K[{j}]: bits={bits}, verified={verified}, PRINTABLE={is_printable}")
            print(f"  m = {m}")
            print(f"  bytes: {m_bytes}")
            if is_printable:
                print(f"  FLAG CANDIDATE: {s}")
        else:
            print(f"Va=K[{i}], Vb=K[{j}]: bits={bits}, verified={verified}, not printable")

print()
print("=== Direct exponent inversion (for k=1 and k=2 cases) ===")
# For k_i=1: K = m^(1337-N), group exponent = (1337-N) mod lambda
# For k_i=2: K = m^(1337-2N), group exponent = (1337-2N) mod lambda

for k in range(3):
    exp_mod = (1337 - k * N) % lam
    g = gcd(exp_mod, lam)
    print(f"k={k}: group exponent = {exp_mod}, gcd = {g}")
    if g == 1:
        d = pow(exp_mod, -1, lam)
        for idx, Kv in enumerate(K_vals):
            m = pow(Kv, d, N)
            m_bytes = m.to_bytes((m.bit_length() + 7) // 8, 'big')
            try:
                s = m_bytes.decode('ascii')
                is_printable = all(32 <= ord(c) < 127 for c in s)
            except Exception:
                is_printable = False
                s = '?'
            print(f"  K[{idx}]: bits={m.bit_length()}, printable={is_printable}, s={s[:50] if is_printable else '?'}")
    elif g == 7:
        # 7 solutions - need to find correct one
        # The 7th roots mod p and mod q via CRT
        print(f"  (7 solutions exist - use Sage for nth_root)")
