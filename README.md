# Secure your computers with your agent

If an AI agent works on your computers, it can also look after them. This is a walk it can take with you: fifteen steps,
each with what to look at and what to change, and where it matters what it costs you and how to go back.

It is written for one person or a small team with a few computers, a phone, some servers and agents that hold keys. It
grew out of doing exactly this on real machines.

## How to use it

Give your agent this sentence:

> Read `WALK.md`, run `check.py` on each of my computers, and take the walk with me. Look first. Change nothing before I
> say yes to that step.

- **[WALK.md](WALK.md)** is for the agent: the rules it follows and the fifteen steps.
- **[check.py](check.py)** looks at the computer it runs on. It reads only, needs nothing installed besides Python 3, and
  prints no secret. It sends nothing about you anywhere (on a Mac the system asks Apple which updates wait). Keep its table
  private: it lists what is open and the names of your keys. Read it before you run it; it is short.
- **[WHY.md](WHY.md)** is for you: how each thing breaks, with real cases, in plain words.

## The one idea

Attackers rarely break encryption. They walk a chain: onto one computer, from there to whatever it can reach, and on until
they touch money or your accounts. So make every step short, and notice when something new appears.

## What this is not

It does not make anyone safe against everything, and it is not an audit. It closes the ordinary holes, in the order in
which closing them pays. Most of it is free. Where a step costs money or makes your day slower, it says so.

## Licence

MIT, see [LICENSE](LICENSE). Take it, change it, translate it.
