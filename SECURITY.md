# Security

## Supported versions

Only the latest release of each addon gets fixes, for each client it ships on (Retail and WoW: Forever).

## What counts

Addons run inside the game's sandbox, so most bugs are just bugs. Please report these privately instead:

- another player can make the addon do something by sending it a message: run code, corrupt or wipe saved data, freeze or crash the client, or read data the owner did not share
- a shared or imported file (a journal entry, a package, a backup string) can do the same when someone opens it
- the addon leaks something it should not, such as private notes to people who were not meant to see them

## How to report

Do not open a public issue. Instead:

1. Use **Report a vulnerability** on the repo's **Security** tab, if it is there, or
2. Contact an [org owner](https://github.com/orgs/The-Broken-Compass/people) directly.

Say which addon and client, the addon version, and how to reproduce it. A saved variables file or the message that triggers it helps a lot.

We are a small volunteer team, so give us a little time. We will let you know when we have read the report and again when a fix is out, and credit you in the release notes if you want.
