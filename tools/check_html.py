import glob, re, sys
from html.parser import HTMLParser

VOID = {'br', 'img', 'hr', 'meta', 'link', 'input', 'source', 'wbr'}
AUTO = {'p', 'li'}  # tolerate implicit closes


class P(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack, self.errs = [], []

    def handle_starttag(self, t, a):
        if t in VOID:
            return
        if t in AUTO and self.stack and self.stack[-1] == t:
            self.stack.pop()
        self.stack.append(t)

    def handle_endtag(self, t):
        if t in VOID:
            return
        if t not in self.stack:
            self.errs.append(f'stray </{t}> line {self.getpos()[0]}')
            return
        while self.stack and self.stack[-1] != t:
            x = self.stack.pop()
            if x not in AUTO:
                self.errs.append(f'unclosed <{x}> before </{t}> line {self.getpos()[0]}')
        self.stack.pop()


paths = sys.argv[1:] or glob.glob('content/guides/*.html') + glob.glob('content/cities/*.html')
bad = 0
for f in sorted(paths):
    s = open(f, encoding='utf-8').read()
    s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
    p = P(); p.feed(s); p.close()
    left = [x for x in p.stack if x not in AUTO]
    if p.errs or left:
        bad += 1
        print(f, p.errs[:4], 'left open:', left)
print('files with problems:', bad, 'of', len(paths))
