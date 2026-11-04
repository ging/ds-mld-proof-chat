import re, html
from markdown_it import MarkdownIt

SRC = '/downloads/file-e5bbbfd1.txt'
lines = open(SRC, encoding='utf-8').read().split('\n')

i, header = 0, []
while i < len(lines) and not re.match(r'^=+\s*$', lines[i]):
    header.append(lines[i]); i += 1

paras, cur = [], []
for ln in header:
    if ln.strip(): cur.append(ln.strip())
    elif cur: paras.append(' '.join(cur)); cur = []
if cur: paras.append(' '.join(cur))
title = paras[0]
desc = (paras[1] if len(paras) > 1 else '').replace('Instincrt', 'Instinct')
notes = paras[2:]

msg_re = re.compile(r'^\[(\d{2}):(\d{2}):(\d{2})\]\s+(.+?):\s*$')
blocks, n = [], len(lines)
while i < n:
    ln = lines[i]
    if re.match(r'^=+\s*$', ln):
        i += 1
        while i < n and not lines[i].strip(): i += 1
        date = lines[i].strip(); i += 1
        while i < n and (re.match(r'^=+\s*$', lines[i]) or not lines[i].strip()): i += 1
        blocks.append(('date', date)); continue
    m = msg_re.match(ln)
    if m:
        t, sender = f'{m.group(1)}:{m.group(2)}', m.group(4)
        i += 1; body = []
        while i < n and not msg_re.match(lines[i]) and not re.match(r'^=+\s*$', lines[i]):
            body.append(lines[i]); i += 1
        while body and not body[-1].strip(): body.pop()
        blocks.append(('msg', t, sender, '\n'.join(body))); continue
    i += 1

print('title:', title)
print('messages:', sum(1 for b in blocks if b[0] == 'msg'))
print('dates:', [b[1] for b in blocks if b[0] == 'date'])

md = MarkdownIt('commonmark', {'html': False})

def render_body(text):
    text = re.sub(r'(https?://[^\s<>\[\]]+)', r'<\1>', text)
    out = md.render(text)
    out = re.sub(r'\[(nontechnical discussion omitted|passage omitted: internal technical details)\]',
                 r'<span class="omitted">[\1]</span>', out)
    out = re.sub(r'\[(document|image): ([^\]]+)\]',
                 r'<span class="att">\1: \2</span>', out)
    return out

COLORS = {'Researcher': '#1b7f8f', 'AI-Agent': '#7c4bc4'}

msgs_html = []
for b in blocks:
    if b[0] == 'date':
        msgs_html.append(f'<div class="day"><span>{html.escape(b[1])}</span></div>')
    else:
        _, t, sender, body = b
        side = 'out' if sender == 'AI-Agent' else 'in'
        color = COLORS.get(sender, '#555')
        msgs_html.append(
            f'<div class="msg {side}">'
            f'<div class="sender" style="color:{color}">{html.escape(sender)}</div>'
            f'<div class="body">{render_body(body)}'
            f'<span class="time">{t}</span></div></div>')

chat = '\n'.join(msgs_html)
def clean(p):
    return re.sub(r'</?p>', '', render_body(p).strip())
if len(notes) == 1:
    notes_html = '<p>' + clean(notes[0]) + '</p>'
else:
    notes_html = '<ul>' + '\n'.join(f'<li>{clean(p)}</li>' for p in notes) + '</ul>'

CSS = """
* { box-sizing: border-box; }
body { margin:0; font-family: "Segoe UI", Helvetica, Arial, sans-serif; background:#ffffff; }
.page { max-width: 860px; margin: 0 auto; }
.intro { background:#ffffff; margin: 24px 16px; padding: 20px 24px; border-radius: 10px;
  border: 1px solid #e9edef; color:#111b21; line-height:1.5; }
.intro h1 { font-size: 1.35rem; margin: 0 0 10px; }
.intro p { margin: 0 0 10px; }
.intro ul { margin: 6px 0 0; padding-left: 20px; }
.intro li { margin-bottom: 6px; }
.chat { background:#f0f2f5; margin: 0 16px 24px; padding: 18px 10px 26px; border-radius: 10px; overflow:hidden; border: 1px solid #e9edef; }
.day { text-align:center; margin: 12px 0; clear: both; }
.day span { background:#e7f2f8; color:#54656f; font-size:12.5px; padding:5px 12px;
  border-radius:7.5px; box-shadow:0 1px .5px rgba(11,20,26,.13); text-transform:uppercase; }
.msg { max-width: 72%; margin: 3px 8px; padding: 6px 9px 4px; border-radius: 7.5px;
  box-shadow: 0 1px .5px rgba(11,20,26,.13); font-size: 14.2px; line-height: 1.38; color:#111b21; }
.msg.in { float:left; clear:both; background:#ffffff; border:1px solid #e9edef; border-top-left-radius:0; }
.msg.out { float:right; clear:both; background:#d9fdd3; border-top-right-radius:0; }
.sender { font-size: 12.8px; font-weight: 600; margin-bottom: 2px; }
.body p { margin: 0 0 6px; }
.body p:last-child { margin-bottom: 0; }
.body ul, .body ol { margin: 4px 0 6px; padding-left: 22px; }
.body li { margin-bottom: 3px; }
.body code { background: rgba(0,0,0,.06); padding: 1px 4px; border-radius: 4px; font-size: 13px; }
.body a { color:#027eb5; word-break: break-all; }
.time { float: right; font-size: 11px; color:#667781; margin: 10px 0 0 10px; }
.omitted { font-style: italic; color:#8696a0; font-size: 12.5px; }
.att { font-style: italic; color:#54656f; }
.att::before { content: "\\1F4CE\\00A0"; font-style: normal; }
.footer { color:#8696a0; font-size:12px; text-align:center; padding: 0 16px 24px; }
@media (max-width: 600px) { .msg { max-width: 85%; } }
"""

page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<style>{CSS}</style>
</head>
<body>
<div class="page">
  <div class="intro">
    <h1>{html.escape(title)}</h1>
    <p>{html.escape(desc)}</p>
    {notes_html}
  </div>
  <div class="chat">
{chat}
  </div>
  <div class="footer">Rendered from an edited excerpt. Quoted messages are shown as supplied in the edited excerpt, without independent verification of their technical claims.</div>
</div>
</body>
</html>
"""

open('/home/sandbox/ds-chat/site/index.html', 'w', encoding='utf-8').write(page)
open('/home/sandbox/ds-chat/site/.nojekyll', 'w').write('')
print('wrote', len(page), 'bytes')
