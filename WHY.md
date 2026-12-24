# Why, in plain words

One short part per thing. Each case links to its source.

## Your computer is the first link
Whoever runs a program as you has your logged-in browser, your keys and your tokens in the same second. The usual ways in
are a job interview with "please run this test", a poisoned installer from a search result, and a package with a stranger's
code in it. In February 2025 about $1.5 billion went from the exchange Bybit;
[the FBI named North Korea](https://www.ic3.gov/psa/2025/psa250226). So: what holds money does not run strangers' code.

## Keys are passwords for programs
Whoever reads one *is* that program. They end up in backups, git, logs and chat with an agent. Few copies, each good for
one thing, and a new one after any slip.

Two things that surprise people. A key that was once in a public repository is still there after you delete it, in the old
version, and programs look for new ones all day. And a key in the environment of one program can be read by every other
program that runs as you.

## What you publish says more than you think
Not only keys. A test with a real address in it, a commit with your private mail, a folder path with your name: each is small,
together they say who you are, where you live and what runs there. It is much easier to stop it before the push than after.

## Packages run code from strangers
- **[xz, 2024](https://www.openwall.com/lists/oss-security/2024/03/29/4):** a helper who had earned trust over a long time hid
  a way into SSH in a compression library. One engineer noticed because logins were slower.
- **[Shai-Hulud, September 2025](https://socket.dev/blog/ongoing-supply-chain-attack-targets-crowdstrike-npm-packages):** it
  spread through nearly 500 npm packages.
- **[Ledger Connect Kit, December 2023](https://www.ledger.com/blog/security-incident-report):** a former employee was tricked
  out of a login, and poisoned versions went out the same morning.

A week's wait for new versions keeps you out of the second kind. The third was fetched by web pages as they opened, so no wait
helps: there it counts that your wallet shows you what you sign.

## Networks
Encryption on the way is solved. What fails is the door: a password, an old key, a program that listens on every address.
[regreSSHion, 2024](https://www.qualys.com/2024/07/01/cve-2024-6387/regresshion.txt) could let strangers in through SSH
itself, without any login, on many Linux servers. A program you started "only to try something" often listens on every
address, and with IPv6 there may be no router in between. So the door should not face the internet at all when a private
network will do.

A private network has a door of its own: whoever holds your login there can add a device. That is what the second yes is
for.

## Agents
An agent cannot tell for sure what is your wish and what is a sentence in a mail. Asking it nicely is not a lock. Limits
that sit outside it are: a cap, a second yes, a key it does not have.

## People to follow
[Simon Willison](https://simonwillison.net) on agents · [Socket](https://socket.dev/blog) and
[Aikido](https://www.aikido.dev/blog) on packages ·
[Qualys](https://blog.qualys.com/vulnerabilities-threat-research) on Linux and SSH ·
[Security Alliance](https://securityalliance.org) on crypto · [EFF](https://ssd.eff.org) on protecting yourself in general ·
[Canarytokens](https://canarytokens.org) for free alarms: a fake key that tells you when somebody tries it.
