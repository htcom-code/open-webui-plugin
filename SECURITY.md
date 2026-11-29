# Security Policy

## Reporting a vulnerability

**Do not open a public issue.** Use GitHub's private reporting —
[Security → Report a vulnerability](https://github.com/htcom-code/open-webui-plugin/security/advisories/new)
— or email <htjulia1@gmail.com>.

Include the plugin and its version, the Open WebUI version, and what you did to trigger
it. A proof of concept that runs is worth more than a description of one.

Expect an acknowledgement within a week. This is a small project with no on-call; you
will get a real estimate for a fix rather than a promise.

## What happens after you report

The report is triaged against the scope below and you are told which side it landed on
and why. A fix ships as a new plugin version with a GitHub advisory naming the versions
affected, and you are credited unless you ask not to be. There is no bounty.

Please give the fix a chance to ship before disclosing publicly. If it is taking too
long, say so.

## Supported versions

Only the latest version of each plugin. Users install by pasting a file, so there is no
older line to patch — the fix is to paste the new file.

## The trust model you are opting into

An Open WebUI **Function** (Action, Filter, Pipe) is Python that an administrator pastes
into the server. It runs **in the server process with the server's privileges**: it can
read the database, the environment and the filesystem. Open WebUI does not sandbox it.
An Action can also send JavaScript to the browser of the user who clicked it, where it
runs with that user's session.

So the honest boundary is: **installing a plugin from here means trusting this code as
much as you trust Open WebUI itself.** Read it before pasting it. Each plugin is a single
file so that this is practical.

## What is in scope

- A plugin reading or returning data that belongs to **another user** — another user's
  chat, a chat the caller only named by ID, a file the caller has no access to.
- Text from a message, a chat title or a model response reaching the browser as
  **code** rather than data — for example breaking out of the string a plugin hands to
  the browser.
- A plugin making a network request, writing to disk or changing server state that its
  README does not declare.
- A plugin's `requirements:` line pulling something other than what the README says.

## What is not

- **What Open WebUI allows every Function to do.** Running server-side Python with full
  privileges is the platform's design, not a defect in a plugin. Report those to
  [Open WebUI](https://github.com/open-webui/open-webui/security).
- **A malicious administrator.** Whoever can install Functions already controls the
  server.
- **Content the model wrote.** A plugin that saves a response saves what the model
  produced; a dangerous link inside it is the model's output, not the plugin's.
