from Crypto.Util.number import long_to_bytes

N = 65667982563395257456152578363358687414628050739860770903063206052667362178166666380390723634587933595241827767873104710537142458025201334420236653463444534018710274020834864080096247524541536313609304410859158429347482458882414275205742819080566766561312731091051276328620677195262137013588957713118640118673
m_recovered = 26527879494990827660620249337748218574551804213023879551640131619100090360637785940571671017219427162261756440832823456490817831516523048568826447459186895889474826044213028196831684619680497561028649869178625609619699413001695979099893905244285813978673481655408440568427831451001742738534017891682476826386

FLAG_LEN = 131
m_131_min = 256**130
m_131_max = 256**131

k_start = max(0, (m_131_min - m_recovered) // N)
k_end = (m_131_max - m_recovered) // N

# Filter: k ≡ 59 (mod 256) [for last byte = '}']
k0_mod = 59
r = k_start % 256
if r <= k0_mod:
    k_first = k_start + (k0_mod - r)
else:
    k_first = k_start + (256 - r + k0_mod)

print(f'k range: {k_start} to {k_end}')
print(f'First k with correct last byte: {k_first}')
print(f'Total candidates: {(k_end - k_first) // 256 + 1}')

count = 0
for k in range(k_first, k_end + 1, 256):
    m = m_recovered + k * N
    if m < m_131_min or m >= m_131_max:
        continue
    b = long_to_bytes(m)
    if len(b) == FLAG_LEN and all(32 <= x <= 126 for x in b):
        print('[+] FLAG: ' + b.decode())
        break
    count += 1
    if count % 50000 == 0:
        print(f'  checked {count} candidates...')
else:
    print(f'Done. No flag found with }} ending. Checked {count} candidates.')
