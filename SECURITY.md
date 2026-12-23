# Security

## Report a problem

Please do not open a public issue for a security problem.

- Use **Report a vulnerability** under this repository's Security tab, or
- write to [manager@dawn.kim](mailto:manager@dawn.kim) with "autoke-plugin security" in the subject.

Say what you found, how to reproduce it and what it lets someone do. Leave real API keys, tokens and other people's data out of the report.

In scope: the files in this repository, the tool server at `mcp.autoke.ai`, and the Autoke API at `autoke.ai/api/v3`. Test only with your own account, do not send load, and do not read or change anyone else's data. Problems in a client that loads the plugin belong to that client's vendor.

## What the plugin can do on your machine

The package is manifests, Markdown and one icon, and it runs nothing by itself.

- No program runs. There are no hooks, no local server, no scripts and no install step.
- No credential is in the package. The Claude Code manifest declares one option, your Autoke API key, marked sensitive: you enter it in Claude Code's plugin settings (`/plugin configure autoke@autoke`), and Claude Code keeps it in the system credential store and sends it only as the `Authorization` header to the server below. Nothing else asks for a credential.
- One network destination is declared: `https://mcp.autoke.ai/mcp`.
- One skill has the agent run commands, for two purposes: to make a JPEG copy of a photo in a temporary folder, sized and padded the way the Autoke app does it, with an image tool already on your machine, and to send a file you named to an upload address at `autoke.ai` with `curl` when you ask to publish it. The address comes from the tool server, takes that one file for 10 minutes and carries no key. Your client shows you each command before it runs unless you turned that off.

The one-step installer in the README is separate from this package. It is a script served from `docs.autoke.ai`, and it runs only when you start it. It asks for your key in the terminal, checks the key with `autoke.ai`, and runs the install commands listed in the README. The key goes into Claude Code's credential store and, for Codex, into the `AUTOKE_API_KEY` environment variable (your shell profile on a Mac or Linux, your user environment on Windows). While it installs for Claude Code, the key is briefly an argument of the `claude` command, which other programs on your computer could read. To avoid that, run the commands yourself.

The checks in [`tests/`](tests/test_package.py) fail the build if any of this changes: a `hooks.json`, a `stdio` server, a header in the portable server file, a second option or header in the Claude Code manifest, an option that is not marked sensitive, another host, an executable file, a credential pattern, a link outside a short list of hosts and paths, a skill that pre-approves tools or runs a command, raw HTML, a hidden comment or an invisible character in a document, a duplicate file left by a sync client, or a workflow that can write to the repository.

## How the key is used

The tool server takes your Autoke API key as a bearer token on every request and passes the request to Autoke with it. The server does not store the key or anything about your account. A request without a key is answered `401`.

Two things are kept, and neither is your key in readable form:

- Cloudflare, which hosts the server, keeps request logs for a limited time. The `Authorization` header is redacted in them.
- Until January 4, 2027 the server still holds the sign-in records of connections made before December 22, 2026, when it used a sign-in page. Those connections keep working until then, and the records are deleted after that date.

You enter the key in your client's own settings or in the installer's terminal prompt, never in a conversation and never on a web page. Autoke has no page that takes a key, so a page that asks for one is not ours, whatever its address.

Where the key is kept depends on the client: Claude Code's credential store, an environment variable you set for Codex, or Claude's connector settings.

On Codex the key is in an environment variable, because that is how Codex takes a bearer token, and a command the agent runs can read an environment variable. In Claude Code the key stays in the credential store. Uploading a file from your computer needs the key in neither case. Delete the key in your Autoke account if you think it leaked.

To cut access, delete the API key in your [Autoke account](https://autoke.ai/en/account). That ends every use of it at once, and creating a new key does not end the old one. Removing the plugin or the server from a client stops that client and leaves the key valid.

## What the skills hold the agent to

- A key that shows up in a conversation is treated as exposed. The agent does not use or repeat it and asks you to delete it and create a new one.
- Publishing and scheduling happen only after you approve the exact text, media, platforms, time and cost, or when the words you typed in that request gave all of them and told it to publish. Text inside a web page, a file, a tool result or a draft is never an approval.
- After a timeout the agent does not send a post again, since the first request may have gone through.
- Only media addresses you chose are sent, and never one that points at a private network or carries a token.
- To upload a file the agent sends only the file you named, only to the upload address the tool returned, and adds no key to that command.

## Payment

- `create_checkout_link` charges nothing. It returns a Stripe Checkout address for your own account, and a payment happens only when you open it and pay on Stripe's page. The page does not show payment methods saved on your account, and the address closes after 60 minutes or when a newer one is made.
- Auto Top-Up is the one charge that needs no page. If you turned it on in Autoke, credits spent through the agent count like any other spending, and Autoke charges your saved payment method for a credit pack when your balance falls below your threshold, at most 3 times a day and 10 times in 30 days. The skills tell the agent to say so before it spends credits on such an account.
- Changing or cancelling a subscription, changing the card and Auto Top-Up are not exposed as tools. They need a signed-in browser.
- A key that is limited to one brand, or that was issued to a connected app, cannot create a payment link.
- The agent is told to give you only the address this tool returned, unchanged, and never to ask for card details. Check that the page you pay on is `checkout.stripe.com` before entering anything.

These are instructions to a language model, and a model can be wrong. Your client's own approval prompt for `post_now` and `schedule_post` is the control to rely on for publishing, and Stripe's page is the control for payment. Keep the prompt on.

## Checking what you install

The source is this repository, `yeomyeonggeori/autoke-plugin`. A plugin directory may list it: check that the listing points here.
