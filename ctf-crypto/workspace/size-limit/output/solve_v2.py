from Crypto.Util.number import long_to_bytes, bytes_to_long

N = 65667982563395257456152578363358687414628050739860770903063206052667362178166666380390723634587933595241827767873104710537142458025201334420236653463444534018710274020834864080096247524541536313609304410859158429347482458882414275205742819080566766561312731091051276328620677195262137013588957713118640118673
e = 65537
c = 58443816925218320329602359198394095572237417576497896076618137604965419783093911328796166409276903249508047338019341719597113848471431947372873538253571717690982768328452282012361099369599755904288363602972252305949989677897650696581947849811037791349546750246816657184156675665729104603485387966759433211643
d = 14647215605104168233120807948419630020096019740227424951721591560155202409637919482865428659999792686501442518131270040719470657054982576354654918600616933355973824403026082055356501271036719280033851192012142309772828216012662939598631302504166489383155079998940570839539052860822636744356963005556392864865

m_recovered = pow(c, d, N)

FLAG_LEN = 131
MOD3 = 256**3  # modulus for 3-byte constraint
m_131_min = 256**130
m_131_max = 256**131

k_start = max(0, (m_131_min - m_recovered) // N)
k_end = (m_131_max - m_recovered) // N

# N is coprime to 256^3 (N is odd), so inv exists
inv_N_mod3 = pow(N % MOD3, -1, MOD3)
m_rec_mod3 = m_recovered % MOD3

print(f"k range: {k_start} to {k_end} ({k_end - k_start} values)")
print(f"Searching using 3-byte (LSB) constraint...")
print(f"Total patterns: 95^3 = {95**3}, ~{95**3 * ((k_end - k_start) // MOD3 + 1)} full checks expected")

PRINTABLE_MIN = 0x20
PRINTABLE_MAX = 0x7e

found = []

count = 0
for b0 in range(PRINTABLE_MIN, PRINTABLE_MAX + 1):
    for b1 in range(PRINTABLE_MIN, PRINTABLE_MAX + 1):
        for b2 in range(PRINTABLE_MIN, PRINTABLE_MAX + 1):
            v = b0 | (b1 << 8) | (b2 << 16)
            # k*N ≡ (v - m_recovered) (mod MOD3)
            k_base = ((v - m_rec_mod3) * inv_N_mod3) % MOD3

            # Enumerate k values in [k_start, k_end] with k ≡ k_base (mod MOD3)
            k_first = k_base
            if k_first < k_start:
                diff = k_start - k_first
                k_first += ((diff + MOD3 - 1) // MOD3) * MOD3
            elif k_first > k_end:
                continue

            k = k_first
            while k <= k_end:
                count += 1
                m = m_recovered + k * N
                b = m.to_bytes(FLAG_LEN, 'big') if m < m_131_max else None
                if b and all(PRINTABLE_MIN <= x <= PRINTABLE_MAX for x in b):
                    flag = b.decode('ascii')
                    print(f"\n[+] FLAG FOUND: {flag}")
                    found.append(flag)
                k += MOD3

print(f"\nTotal full checks: {count}")
if not found:
    print("No flag found with all-printable constraint.")
    # Fall back: show m_recovered bytes
    print(f"m_recovered bytes: {long_to_bytes(m_recovered)}")
