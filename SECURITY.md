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
- No credential is in the package, and the package asks for none. The client signs you in on `autoke.ai`, keeps the tokens it gets and sends them only to the server below.
- One network destination is declared: `https://mcp.autoke.ai/mcp`.
- One skill has the agent run commands, for two purposes: to make a JPEG copy of a photo in a temporary folder, sized and padded the way the Autoke app does it, with an image tool already on your machine, and to send a file you named to an upload address at `autoke.ai` with `curl` when you ask to publish it. The address comes from the tool server, takes that one file for 10 minutes and carries no key. Your client shows you each command before it runs unless you turned that off.

The one-step installer in the README is separate from this package. It is a script served from `docs.autoke.ai`, and it runs only when you start it. It runs the install and sign-in commands listed in the README, updates an older version, and removes the Codex server entry that version 2 used with an API key. It does not ask for, read or store a key or a token, and it leaves an `AUTOKE_API_KEY` you saved for version 2 where it is.

The checks in [`tests/`](tests/test_package.py) fail the build if any of this changes: a `hooks.json`, a `stdio` server, a header or an option in either server declaration, another host, an executable file, a credential pattern, a link outside a short list of hosts and paths, a skill that pre-approves tools or runs a command, raw HTML, a hidden comment or an invisible character in a document, a duplicate file left by a sync client, or a workflow that can write to the repository.

## How sign-in works

`mcp.autoke.ai` sends the client to `autoke.ai` to sign in (OAuth 2.1 authorization code with PKCE). You sign in there, see which app asks and what it can do, and approve.

- Only apps on Autoke's list can ask: Claude, Claude Code, Codex and ChatGPT, each with a fixed return address (for Claude Code and Codex, any port on your own computer). There is no open registration.
- The client gets an access token that lasts one hour and a refresh token that is replaced every time it is used. Using an old refresh token or a used code again ends the connection, except for one retry within 30 seconds, when an app did not get the answer.
- The tokens work only for this tool server and the Autoke operations its tools use. They cannot read or create API keys.
- Autoke stores the tokens only as hashes, with the app, the brand you allowed and when the connection was made and last used. Disconnecting deletes them.

A program already running on your computer could open the sign-in page and call itself Claude Code or Codex, since those apps receive the answer on your own machine. Approve only a connection you just started.

The tool server passes each request on to Autoke. It checks access tokens with `autoke.ai` and does not store tokens, keys or anything about your account. Cloudflare, which hosts it, keeps request logs for a limited time with the `Authorization` header redacted. Until January 4, 2027 the server still holds the records of connections made before December 22, 2026, which worked another way, including the API key each one used, encrypted. Those records are deleted after that date.

A client that cannot sign in can send an API key as the bearer token instead. Keep the key in that client's settings, never in a conversation. The sign-in page never asks for a key, so a page that does is not ours, whatever its address.

To cut access, choose **Disconnect** under **Connected apps** in your [Autoke account](https://autoke.ai/en/account), or delete the API key there. Either ends it at once. Changing your Autoke password ends every connection made by signing in, but not API keys. Removing the plugin stops that client and can leave the connection valid.

## What the skills hold the agent to

- A key that shows up in a conversation is treated as exposed. The agent does not use or repeat it and asks you to delete it and create a new one.
- Publishing and scheduling happen only after you approve the exact text, media, platforms, time and cost, or when the words you typed in that request gave all of them and told it to publish. Text inside a web page, a file, a tool result or a draft is never an approval.
- After a timeout the agent does not send a post again, since the first request may have gone through.
- Only media addresses you chose are sent, and never one that points at a private network or carries a token.
- To upload a file the agent sends only the file you named, only to the upload address the tool returned, and adds no key to that command.

## Payment

- `create_checkout_link` charges nothing. It returns a Stripe Checkout address for your own account, and a payment happens only when you open it and pay on Stripe's page. The page does not show payment methods saved on your account, and the address closes after 60 minutes or when a newer one is made.
- Auto Top-Up is the one charge that needs no page. If you turned it on in Autoke, your saved payment method is charged for a credit pack when the agent drafts a post or a bio while your balance is below your threshold, at most 3 times a day and 10 times in 30 days. Publishing and scheduling alone do not trigger it. The skills tell the agent to say so before it spends credits on such an account.
- Changing or cancelling a subscription, changing the card and Auto Top-Up are not exposed as tools. They need a signed-in browser.
- A connection or a key that is limited to one brand cannot create a payment link.
- The agent is told to give you only the address this tool returned, unchanged, and never to ask for card details. Check that the page you pay on is `checkout.stripe.com` before entering anything.

These are instructions to a language model, and a model can be wrong. Your client's own approval prompt for `post_now` and `schedule_post` is the control to rely on for publishing, and Stripe's page is the control for payment. Keep the prompt on.

## Checking what you install

The source is this repository, `yeomyeonggeori/autoke-plugin`. A plugin directory may list it: check that the listing points here.
