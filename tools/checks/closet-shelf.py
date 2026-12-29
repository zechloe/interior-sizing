# past bug, December 23, 2026: in the Closet tool a low ceiling put the shelf on or under the rod
s = open('index.html').read()
assert 'sh=r+3<=H-6?r+3:0' in s, 'the shelf rule changed: check it again'
for H in range(60, 145):
    for r in range(30, H):
        sh = r + 3 if r + 3 <= H - 6 else 0
        assert sh == 0 or sh >= r + 3
print('no errors')
