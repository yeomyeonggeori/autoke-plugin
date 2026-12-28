# autoke-plugin

[Autoke](https://autoke.ai/en) writes social posts in your brand's voice and publishes them to the channels you have connected. This plugin brings that into the AI agent you already use: draft a post, review it in the conversation, then publish it, schedule it or cancel it. It also reads your plan and credit balance and opens a Stripe page when you want to subscribe or buy credits.

```text
> Use Autoke to draft a Threads post about our new peach ade,
  then schedule it for tomorrow at 9 a.m. Seoul time.
```

The package follows [Agent Plugins](https://agent-plugins.org) 1.0.0. It contains skills and the address of Autoke's tool server, and nothing that runs on your machine.

## Install

### In one step

You need no API key. Claude Code or Codex must already be on your computer. The installer sets up the plugin for whichever it finds and opens Autoke in your browser, where you sign in and choose **Connect**.

- **Windows**: [download the installer](https://docs.autoke.ai/en/install/autoke-install.cmd) and double-click it. If "Windows protected your PC" appears, choose **More info**, then **Run anyway**. In PowerShell you can run this instead:

  ```powershell
  irm https://docs.autoke.ai/en/install/install.ps1 | iex
  ```

- **Mac or Linux**: open Terminal and run:

  ```sh
  curl -fsSL https://docs.autoke.ai/en/install/install.sh | sh
  ```

- **Claude Code inside VS Code**: open the [VS Code install link](https://docs.autoke.ai/en/install/vscode) and install. Then type `/mcp` in the chat, choose autoke and sign in.

When it says "Done", close Claude Code and Codex, then open them again. The installer is a script on Autoke's site, not part of this package. You can read it at [install.sh](https://docs.autoke.ai/en/install/install.sh) or [install.ps1](https://docs.autoke.ai/en/install/install.ps1) before you run it, or run the commands below yourself.

### Claude Code

```sh
claude plugin marketplace add yeomyeonggeori/autoke-plugin
claude plugin install autoke@autoke
claude mcp login plugin:autoke:autoke
```

### Codex

```sh
codex plugin marketplace add yeomyeonggeori/autoke-plugin
codex plugin add autoke@autoke
codex mcp login autoke
```

### Updating from 2.x

Version 2 used an API key. The simplest way is to run the installer again. To do it yourself:

```sh
claude plugin marketplace update autoke
claude plugin update autoke@autoke
claude mcp login plugin:autoke:autoke
```

```sh
codex plugin marketplace upgrade autoke
codex plugin add autoke@autoke
codex mcp remove autoke
codex mcp login autoke
```

`codex mcp remove autoke` removes the entry that used the key. While it is there, Codex keeps using the key. Once you are signed in, you can delete the old key in your [Autoke account](https://autoke.ai/en/account).

### Claude on the web, desktop and mobile

Add `https://mcp.autoke.ai/mcp` as a custom connector, then sign in to Autoke and approve. The [connection guide](https://docs.autoke.ai/en/claude) walks through it. The connector gives you the tools without the skills in this package.

### Other clients

A client that reads Agent Plugins loads `plugin.json`, `skills/` and `mcp.json` from a checkout of this repository. Signing in works from Claude, Claude Code and Codex. In any other MCP client, add `https://mcp.autoke.ai/mcp` as a remote Streamable HTTP server that sends the header `Authorization: Bearer` followed by an [API key](https://autoke.ai/en/account?api-key=other).

If you added that server by hand before, remove the old entry, or every tool shows up twice.

## Signing in

The sign-in happens on a page at `autoke.ai` in your own browser. It shows the app that asks, what it will be able to do and which brands to allow. If it opens when you did not start a connection yourself, choose **Cancel**.

To end a connection, choose **Disconnect** under **Connected apps** in your [Autoke account](https://autoke.ai/en/account). The app stops working at once. Removing the plugin alone can leave the connection listed there. Changing your Autoke password ends every connection.

The sign-in page never asks for an API key, and the agent never needs your password or a key. Do not type either into a conversation.

## Files on your computer

In a client that can run commands on your machine, such as Claude Code or Codex, the agent can publish a photo or a video straight from a file. It asks Autoke for an upload address that takes that one file for 10 minutes, sends the file there with `curl`, and uses the address of the uploaded file in the post. That command carries no credential. A photo is first prepared the way the Autoke app prepares it in the browser: the agent makes a JPEG copy that is 320 to 1440 pixels wide and under 8 MB, with black bars added when its shape is outside what Instagram accepts (4:5 to 1.91:1). Nothing is cut, and your original is not changed.

Claude on the web and mobile cannot read your files, so there a file is given as a public address or uploaded in the Autoke app.

## What it does

| Skill | Use it to | Tools |
| --- | --- | --- |
| [`autoke-write`](skills/autoke-write/SKILL.md) | Draft posts, bios and images in a brand's voice | `generate_post`, `generate_bio`, `generate_image` |
| [`autoke-publish`](skills/autoke-publish/SKILL.md) | Publish now, schedule, list what is scheduled, or cancel it | `post_now`, `schedule_post`, `list_scheduled_posts`, `cancel_scheduled_post` |
| [`autoke-plan`](skills/autoke-plan/SKILL.md) | Plan a week or a campaign and schedule it in one pass | `generate_post`, `schedule_post`, `cancel_scheduled_post` |
| [`autoke-billing`](skills/autoke-billing/SKILL.md) | See the plan and credit balance, get a payment link for a plan or a credit pack | `get_account`, `create_checkout_link` |
| [`autoke-setup`](skills/autoke-setup/SKILL.md) | Connect, fix a failed call, see what needs the Autoke app | `get_account` |

Platforms: X, Instagram, Threads, YouTube and TikTok. `generate_image` is not offered on the hosted server, so images are made in the Autoke app.

| Action | Credits |
| --- | --- |
| Post draft, profile bio | 20 each |
| Image | 300 |
| Publish or schedule | 100 per platform |
| Cancel a scheduled post | refunds 100 |
| Check the account, list scheduled posts, make a payment link | none |

See [pricing](https://autoke.ai/en/pricing) for current plans.

## Paying

The agent never pays for you. When you ask to subscribe or buy credits, it makes a Stripe Checkout page for your account and gives you the address. You open it, see the amount and pay there. The page closes after 60 minutes, and nothing is charged until you pay on it. The page does not show payment methods saved on your account.

One charge can happen without a page: Auto Top-Up. If you turned it on in Autoke, your saved payment method is charged for a credit pack when the agent drafts a post or a bio while your balance is below your threshold, at most 3 times a day and 10 times in 30 days. Publishing and scheduling alone do not trigger it. Turn it off on the billing page if you do not want that.

Changing or cancelling a plan, changing the card and Auto Top-Up are not available to the agent on purpose. You do them on the [billing page](https://autoke.ai/en/billing), signed in.

## What still needs the Autoke app

These stay in [Autoke](https://autoke.ai/en): connecting a channel, changing or cancelling a plan, analytics and making videos. In a client that cannot run commands, uploading a file from your device also stays there, and media is sent by public address. The skills say so instead of guessing.

## Safety

- A published post reaches your real accounts and cannot be undone from here. A scheduled post can be cancelled until it publishes. The agent shows the exact text, media, platforms, time and cost and waits for your yes. It skips the summary only when the words you typed in that request give all of them and tell it to publish. Keep your client's approval prompt for `post_now` and `schedule_post` on.
- The plugin holds no credential, asks for none and runs no code. [SECURITY.md](SECURITY.md) explains the model and how to report a problem.
- Requests carry what you asked to send: text, media addresses and times. See the [privacy policy](https://autoke.ai/en/privacy-policy) and [terms of service](https://autoke.ai/en/terms-of-service).

## Development

```sh
python3 -I -B -m unittest discover -s tests -v
claude plugin validate .
```

The first command needs only Python 3.9 or later. It holds the package to the specification and to the promises in SECURITY.md. `plugin.json` is the source of truth, and `.claude-plugin/plugin.json` copies it for Claude Code, which reads its manifest from that folder.

The manifests declare Agent Plugins 1.0.0, not 1.1.0. A client must reject a version it does not know, and 1.0.0 is the one every client above accepts today.

## 한국어 안내

[오토케](https://autoke.ai/ko)는 브랜드 말투로 SNS 글을 쓰고, 연결해 둔 채널에 올려 주는 서비스입니다. 이 플러그인을 설치하면 쓰던 AI 에이전트 대화창에서 글 초안을 만들고, 확인한 뒤 바로 올리거나 예약하고, 예약을 취소할 수 있습니다.

- 간편 설치: API 키는 필요 없습니다. Claude Code나 Codex가 먼저 설치돼 있어야 합니다. 아래 방법 하나를 고르면 브라우저가 열리고, 오토케에 로그인해 **연결**을 누르면 됩니다. "끝났습니다"가 나오면 Claude Code와 Codex를 닫았다가 새로 엽니다.
  - Windows: [설치 파일](https://docs.autoke.ai/ko/install/autoke-install.cmd)을 받아 더블클릭합니다. 경고 창이 나오면 **추가 정보**, **실행**을 차례로 누릅니다. PowerShell에서는 `irm https://docs.autoke.ai/ko/install/install.ps1 | iex`를 실행해도 됩니다.
  - Mac·Linux: 터미널에서 `curl -fsSL https://docs.autoke.ai/ko/install/install.sh | sh`를 실행합니다.
  - VS Code의 Claude Code: [VS Code에 설치하기](https://docs.autoke.ai/ko/install/vscode)로 설치한 뒤 대화창에 `/mcp`를 입력하고 autoke를 골라 로그인합니다.
- 직접 설치: 위 **Install**의 Claude Code나 Codex 명령을 실행합니다. Claude 웹·앱은 [연결 안내](https://docs.autoke.ai/ko/claude)를 따릅니다.
- 2.x에서 업데이트: 간편 설치를 한 번 더 실행하고 로그인합니다. 예전 API 키는 그 뒤에 지워도 됩니다.
- 연결 끊기: [오토케 계정](https://autoke.ai/ko/account)의 **연결된 앱**에서 **연결 끊기**를 누르면 바로 끊깁니다. 플러그인만 지우면 그 목록에 연결이 남을 수 있습니다. 오토케 비밀번호를 바꿔도 모두 끊깁니다. 직접 연결을 시작하지 않았는데 연결 화면이 열렸다면 **취소**를 누르세요.
- 크레딧: 글 초안·프로필 소개 20, 이미지 300, 게시·예약은 플랫폼당 100이고 예약을 취소하면 100이 돌아옵니다. 잔액·요금제 확인과 예약 목록 조회에는 크레딧이 들지 않습니다.
- 결제: 구독이나 크레딧 충전을 요청하면 에이전트가 Stripe 결제창 주소를 만들어 줍니다. 그 화면에서 금액을 보고 직접 결제하며, 결제창을 만드는 것만으로는 청구되지 않습니다. 다만 오토케에서 자동 충전을 켜 두었다면, 에이전트가 글 초안이나 소개 문구를 만들 때 잔액이 기준보다 적으면 저장된 결제 수단으로 충전 결제가 일어납니다(하루 3회, 30일 10회까지). 게시와 예약만으로는 충전되지 않습니다. 결제창은 60분 뒤 닫힙니다. 구독 변경·해지와 자동 충전은 로그인한 [결제 화면](https://autoke.ai/ko/billing)에서 합니다.
- 게시한 글은 실제 채널에 올라가고 여기서 되돌릴 수 없습니다. 예약은 게시되기 전까지 취소할 수 있습니다. 에이전트가 실행 전에 내용과 비용을 보여 주고 확인을 묻습니다(직접 입력한 요청에 내용·미디어·채널·시각을 모두 적고 올리라고 한 경우에만 바로 실행합니다).
- 내 컴퓨터의 사진·영상: Claude Code·Codex처럼 명령을 실행할 수 있는 앱에서는 에이전트가 그 파일 하나만 10분 동안 올릴 수 있는 주소를 받아 파일을 올린 뒤 게시합니다. 이 과정에 API 키는 쓰이지 않습니다. 사진은 오토케 앱이 하듯 JPEG 사본으로 다듬어 올리고(너비 320~1440px, 인스타그램 비율을 벗어나면 검은 여백), 원본은 바꾸지 않습니다. Claude 웹·모바일에서는 공개 주소로 주거나 오토케에서 올립니다.
- 채널 연결, 성과 분석, 영상 만들기는 [오토케](https://autoke.ai/ko)에서 합니다.
- 문의: [오토케 카카오톡 채널](https://pf.kakao.com/_cWaJn)

## License

[Autoke Plugin License](LICENSE). You may install and use the plugin with Autoke. All other rights are reserved.
