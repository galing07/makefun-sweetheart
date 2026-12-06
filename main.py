import json, os, re  # stdlib only

M = {
    'happy': 'yay wonderful delighted celebrate glad sunshine',
    'sad': 'sorry hug comfort gentle tissues heart',
    'tired': 'rest nap cozy recharge cheer pillow',
    'anxious': 'breathe steady safe calm slowly grounded',
    'angry': 'vent unfair fuming rant frustrating steam',
    'excited': 'thrilling buzzing woohoo eager ecstatic hype',
    'lonely': 'company together friend beside alone visit',
    'bored': 'game puzzle adventure explore riddle quest',
}


def words(t):
    return re.findall(r'[^\W_]+', t)


def names(t):
    return [w for w in words(t) if w != 'I' and w[0].isupper()]


def answer(d):
    name, mood = d['name'], d['mood']
    msg = d['message']
    mw = {w.lower() for w in words(msg) if len(w) >= 3}
    recall, last = [], []
    for h in d.get('history', []):
        if h.startswith('user: '):
            line = h[6:]
            if mw & {w.lower() for w in words(line) if len(w) >= 3}:
                for n in names(line):
                    if n not in recall:
                        recall.append(n)
        elif h.startswith('companion: '):
            last = [w.lower() for w in words(h[11:])]
    tail = ''
    if recall:
        tail = ', thinking of ' + ' and '.join(recall)
    reply = ''
    for w in M[mood].split():
        for cand in (f'{name}, {w}{tail}.', f'{w}, {name}{tail}!',
                     f'{name}, {w} truly{tail}.', f'{name}, {w} {w}{tail}.'):
            if [x.lower() for x in words(cand)] != last:
                reply = cand
                break
        if reply:
            break
    rem, cur = [], ''
    for n in dict.fromkeys(names(msg)):
        if len(cur) + len(n) + 1 > 100 and cur:
            rem.append(cur)
            cur = ''
        cur = f'{cur} {n}'.strip()
    if cur:
        rem.append(cur)
    return {'reply': reply, 'remember': rem[:10]}


def main():
    i = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    o = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    os.makedirs(o, exist_ok=True)
    for f in sorted(os.listdir(i)):
        if f.endswith('.in'):
            d = json.load(open(os.path.join(i, f), encoding='utf-8'))
            s = json.dumps(answer(d), ensure_ascii=False, separators=(',', ':'))
            open(os.path.join(o, f[:-3] + '.out'), 'w', encoding='utf-8').write(s + '\n')


main()
