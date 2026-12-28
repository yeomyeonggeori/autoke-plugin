---
name: autoke-setup
description: Connect, check or disconnect the Autoke tool server, and explain what Autoke can and cannot do from this client. Use when Autoke tools are missing or ask for sign-in, when an Autoke call fails with an authentication, credit or "channel not found" error, or when the user asks how to connect Autoke, whether an API key is needed, what things cost, or how to revoke access (오토케 연결, 로그인, API 키, 크레딧, 채널 연결, 연결 끊기).
compatibility: Requires the Autoke tool server declared in this plugin and an Autoke account to sign in with.
metadata:
  ai.autoke.tool-references: "get_account"
---

# Autoke setup

Autoke writes social posts in a brand's voice and publishes them to the channels a member has connected. This plugin holds no credential. It declares one remote tool server, `https://mcp.autoke.ai/mcp`, and the member connects by signing in to Autoke in their own browser. Work in the user's language.

## Connect

The user connects by signing in on `autoke.ai` in their browser and approving the app. No API key is involved.

| Client | How the user signs in |
| --- | --- |
| Claude Code, with this plugin | Type `/mcp`, choose autoke and sign in |
| Codex, with this plugin | `codex mcp login autoke` in a terminal |
| Claude on the web, desktop or mobile | Settings > Connectors > add custom connector with the server address, then connect |
| An MCP client that Autoke does not list for sign-in | Its setting for an `Authorization: Bearer` header on this server, with an [API key](https://autoke.ai/en/account?api-key=other) the user enters there |

The [connection guide](https://docs.autoke.ai/en/claude) has these steps, and an installer for Claude Code and Codex that suits a user who is new to a terminal. Only the user can finish the sign-in, since it happens in their browser. Tell them to approve only the connection they just started, on a page whose address starts with `autoke.ai`.

A user who set up version 2 with an API key signs in once after updating. In Codex they first run `codex mcp remove autoke`, because the old entry hides the plugin's server.

## Keys and passwords stay out of the conversation

- Never ask for an Autoke password, a code or an API key, in a message, a file, a command or an environment variable.
- If a key appears in the conversation anyway (it starts with `ak_live_`), do not use it, repeat it or store it. Say that it should be treated as exposed and deleted in the [account page](https://autoke.ai/en/account).
- The Autoke approval page never asks for a key. If a page does, whatever its address, the user must not enter it.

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
| HTTP 401, `sign_in_required`, or a message that the connection ended | This client is not connected, or the user disconnected it | The user signs in again, as under Connect |
| A message that the API key is wrong or deleted | This client was set up with a key | The user removes that entry and signs in, or replaces the key in the client's setting |
| HTTP 402 or an insufficient credit error | Not enough credits | Do not retry. Read the balance with `get_account` and offer a payment link or the [Billing](https://autoke.ai/en/billing) page |
| HTTP 403 | The `subuserID` or `promotableID` is not reachable with this connection. A connection limited to one brand reaches only that brand | Ask the user to check the ID, or to connect again and allow more brands |
| `No instagram channel found`, with the platform that is missing | That platform is not connected for the brand in use | `get_account` shows which channels each brand has. The user connects the missing one in Autoke, then asks again |
| A timeout on `post_now` or `schedule_post` | The request may already have been carried out | Do not send it again. Ask the user to check the [Calendar](https://autoke.ai/en/calendar) |

Report the error text as it came back. Do not work around a failure by calling a different tool or changing the request without telling the user.

## Disconnect

- **Disconnect** under **Connected apps** in the [account page](https://autoke.ai/en/account) ends a connection at once. Posts already scheduled stay scheduled.
- Signing out in Claude Code also ends the connection in Autoke. Signing out in Codex, or removing this plugin, stops the client, but the connection can stay listed in the account page until it is ended there.
- Changing the Autoke password ends every connection made by signing in.
- A client set up with an API key stops when that key is deleted in the account page.

Help: [connection guide](https://docs.autoke.ai/en/claude) · [privacy policy](https://autoke.ai/en/privacy-policy) · [KakaoTalk channel](https://pf.kakao.com/_cWaJn)
