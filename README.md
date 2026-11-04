# DS/MLD memory error-detection proof - WhatsApp conversation (technical excerpt)

A static page that renders an edited technical excerpt of a WhatsApp conversation
(Professor Reviriego and AI-agent) about the difference-set (DS) code
majority-logic detection proof, styled as a WhatsApp chat.

- `index.html` - self-contained static page (intro first, then the chat). No build step.
- `conversation-excerpt.txt` - the edited, anonymized source transcript.
- `gen.py` - regenerates `index.html` from the transcript (`python3 gen.py`, needs `markdown-it-py`).

The excerpt is edited and anonymized by its author. Quoted messages are shown as supplied in the edited excerpt,
without independent verification of their technical claims.
