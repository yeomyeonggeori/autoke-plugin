---
name: autoke-setup
description: Connect, check or disconnect the Autoke tool server, and explain what Autoke can and cannot do from this client. Use when Autoke tools are missing or ask for sign-in, when an Autoke call fails with an authentication, credit or "channel not found" error, or when the user asks how to connect Autoke, where to create an API key, what things cost, or how to revoke access (오토케 연결, 로그인, API 키, 크레딧, 채널 연결, 연결 끊기).
compatibility: Requires the Autoke tool server declared in this plugin and an Autoke API key entered in the client's settings.
metadata:
  ai.autoke.tool-references: "get_account"
---

# Autoke setup

Autoke writes social posts in a brand's voice and publishes them to the channels a member has connected. This plugin holds no credential. It declares one remote tool server, `https://mcp.autoke.ai/mcp`, and the member's Autoke API key is entered in the client's own settings, never in the conversation. Work in the user's language.

## Connect

The server takes the member's Autoke API key as a bearer token on every request. The key goes into the client's settings, where the client keeps it. There is no sign-in page.

1. The user creates a key in their Autoke account, at the page for their client: [Claude Code](https://autoke.ai/en/account?api-key=claude-code), [Codex](https://autoke.ai/en/account?api-key=codex), or [a Claude connector](https://autoke.ai/en/account?api-key=claude). For another client, [Autoke account](https://autoke.ai/en/account), under Developer › API Keys. The key is shown once.
2. The user gives the key to the client in the way that client provides:

| Client | Where the key goes |
| --- | --- |
| Claude Code, with this plugin | The plugin's **Autoke API key** option. Installing the plugin does not ask for it: the user runs `/plugin configure autoke@autoke` inside Claude Code and enters the key there. Claude Code keeps it in the system credential store |
| Codex | An environment variable such as `AUTOKE_API_KEY`, then `codex mcp add autoke --url https://mcp.autoke.ai/mcp --bearer-token-env-var AUTOKE_API_KEY` |
| Claude on the web, desktop or mobile | Settings > Connectors > add custom connector, with **API key** as the sign-in method |
| Another MCP client | Its setting for an `Authorization: Bearer` header on this server |

The [connection guide](https://docs.autoke.ai/en/claude) also has an installer for Claude Code and Codex that asks for the key and does all of this. It suits a user who is new to a terminal. The user starts it, not you, because it asks for the key.

3. The user does this themselves, in a settings screen or a terminal. Do not run a command that contains the key, and do not ask the user to tell you the key so that you can.

When the key works, the tools answer. A wrong or deleted key makes the first tool call fail with a message that says so.

## The key never enters the conversation

- Never ask for an API key, and never ask the user to put one in a message, a file, a command or an environment variable for you.
- If a key appears in the conversation anyway (it starts with `ak_live_`), do not use it, repeat it or store it. Say that it should be treated as exposed, and that deleting it in the [account page](https://autoke.ai/en/account), creating a new one and entering that in the client's setting fixes it.
- The only place a key belongs is the client's own setting for this server, or the terminal prompt of the installer in the connection guide. No web page takes an Autoke key: if a page asks for one, even at `mcp.autoke.ai`, the user must not enter it.

## What works here

| The user wants | Tool | Credits |
| --- | --- | --- |
| A post draft | `generate_post` | 20 |
| A profile bio | `generate_bio` | 20 |
| An image for a post | `generate_image`, when the server offers it | 300 |
| To publish now | `post_now` | 100 per platform |
| To schedule | `schedule_post` | 100 per platform, charged when saved |
| To cancel a scheduled post | `cancel_scheduled_post` | refunds 100 per post |
| The plan, the credit balance, brands and connected channels | `get_account` | none |
| The posts waiting to publish | `list_scheduled_posts` | none |
| To subscribe or buy credits | `create_checkout_link`, which returns a Stripe page the user pays on | none |

`get_account` is the first call to make when it is unclear what the account has: it reads only. Platforms are `x`, `instagram`, `threads`, `youtube` and `tiktok`. Credits and prices can change, and the [pricing page](https://autoke.ai/en/pricing) is the source of truth.

## What needs the Autoke app

The tool server has no tools for these. Say so plainly and point to the page instead of guessing or calling a tool that looks close.

| The user wants | Where |
| --- | --- |
| To connect or reconnect a social channel, or add a brand | [Autoke](https://autoke.ai/en) |
| To change or cancel a plan, change the card, or set Auto Top-Up | [Billing](https://autoke.ai/en/billing), signed in. No tool does these, on purpose |
| To edit or reschedule what is already scheduled | [Calendar](https://autoke.ai/en/calendar), or cancel it here and schedule the new version |
| Post performance | [Analytics](https://autoke.ai/en/analytics) |
| To make a short-form video | [Calendar](https://autoke.ai/en/calendar) |
| To publish a file from their computer | The publish skill's file upload, in a client that can run commands. Otherwise the [Calendar](https://autoke.ai/en/calendar) |
| A product ID to pass as `promotableID` | The user supplies it. Never guess an ID. |

## When a call fails

| What comes back | What it means | What to do |
| --- | --- | --- |
| HTTP 401 with `api_key_required` | The client sent no key | The user enters the key in the client's setting, as under Connect |
| A message that the API key is wrong or deleted | The key in the client's setting is not valid | The user creates a key and replaces it in the client's setting |
| HTTP 402 or an insufficient credit error | Not enough credits | Do not retry. Read the balance with `get_account` and offer a payment link or the [Billing](https://autoke.ai/en/billing) page |
| HTTP 403 | The `subuserID` or `promotableID` is not reachable with this key. A key bound to one brand reaches only that brand | Ask the user to check the ID or the key |
| `No instagram channel found`, with the platform that is missing | That platform is not connected for the brand in use | `get_account` shows which channels each brand has. The user connects the missing one in Autoke, then asks again |
| A timeout on `post_now` or `schedule_post` | The request may already have been carried out | Do not send it again. Ask the user to check the [Calendar](https://autoke.ai/en/calendar) |

Report the error text as it came back. Do not work around a failure by calling a different tool or changing the request without telling the user.

## Disconnect

- Removing the `autoke` server or this plugin, or clearing the key in the client's setting, stops this client. The key itself stays valid until it is deleted.
- Deleting the API key in the [account page](https://autoke.ai/en/account) ends every connection made with it at once. Creating a new key does not end the old one.

Help: [connection guide](https://docs.autoke.ai/en/claude) · [privacy policy](https://autoke.ai/en/privacy-policy) · [KakaoTalk channel](https://pf.kakao.com/_cWaJn)
