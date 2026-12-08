# before-paste

Strip emails, phone numbers, and API keys from a file before you paste it into a chat. No model call. The text stays on your machine.

A sample page is at https://paste.dikaci.com. The dikaci.com blog is unchanged.

```bash
python3 before_paste.py notes.txt
```

Redacted text goes to stdout. The count goes to stderr:

```
3 items removed
```

A secret is replaced with `[email]`, `[phone]`, or `[key]`. Ordinary sentences are left as they are. This does not find every secret. It finds the patterns in the tests: common emails, North-American-style phone numbers, and a few published key shapes (`sk-`, `ghp_`, `AKIA`, `AIza`, Slack `xox`).
