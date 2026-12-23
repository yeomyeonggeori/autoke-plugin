---
name: autoke-plan
description: Plan several social posts across days or platforms and schedule the approved plan through Autoke in one pass. Use when the user asks Autoke for a content calendar, a week or month of posts or a campaign, or to schedule many posts at once with Autoke (오토케 콘텐츠 캘린더, 일주일치 게시물, 여러 날 예약, 캠페인 일정).
compatibility: Requires the Autoke tool server declared in this plugin and channels already connected in Autoke.
metadata:
  ai.autoke.tool-references: "generate_post schedule_post cancel_scheduled_post get_account list_scheduled_posts"
---

# Planning and scheduling a run of posts

A plan is a table in the conversation. It reserves nothing and costs nothing until the user approves scheduling it. Work in the user's language.

## 1. Draft the plan

Settle these with the user, asking only for what is missing: the brand, the platforms, the period, how many posts, the time zone, and the topics or the source material. `get_account` reads only and uses no credits: use it to find the brand's `subuserID` and to see which platforms are connected, and do not plan rows for a platform that is missing or has `needsReconnect` true without saying so.

Write the plan as a table with one row per post and platform:

| # | Date and time | Platform | Text | Media |
| --- | --- | --- | --- | --- |

- Give every time with its time zone, in the future. Spread posts across the day unless the user asked for fixed times.
- Write each text for its platform and inside its limit: 280 weighted characters on `x`, where Korean, Japanese and Chinese characters count as 2 and a URL as 23, and 500 characters on `threads`.
- `instagram` rows need an image or a video. `youtube` and `tiktok` rows need a video and the option values the user chose.
- Mark anything still missing, such as an image address, instead of filling it in.

Writing the texts yourself is free. Use `generate_post` only when the user wants Autoke's brand voice. That is 20 credits for each call, so give the total and wait for a yes first.

## 2. Confirm the whole plan and its cost

Before scheduling, show the final table and the total: 100 credits for each row. Ten posts on two platforms are 20 rows and 2000 credits.

- Read `credits.total` with `get_account` and put it next to the total. When the balance is short, say how many rows it covers and let the user choose: fewer rows, or more credits first. Do not start a run the balance cannot finish.
- The approval covers the table as shown. A changed row is confirmed again.
- Approval of the plan as an idea is not approval to schedule it. Ask in words that name the action and the cost.

## 3. Schedule one row at a time

- Call `schedule_post` once per row, in order, and wait for each answer before the next. Do not send rows in parallel.
- `scheduledAt` is ISO 8601 with a UTC offset, such as `2030-08-01T09:00:00+09:00`.
- Rows with the same text, media and time on several platforms may share one call with several `platforms`.
- Stop at the first credit error, and at a timeout or an unclear answer. Do not send that row again. Use `list_scheduled_posts` to see whether the unclear row was saved, and report what was saved so far.
- When one row fails for its own reason, such as a missing channel, record it and go on.

## 4. Report

Finish with the table again, now with a result column and the `postID` of every saved row, plus the credits spent and the rows that failed with their errors.

The calendar in Autoke shows the same reservations, and `list_scheduled_posts` returns them again in a later conversation.

## Changing the plan afterwards

There is no edit tool. To change a scheduled row, cancel it with `cancel_scheduled_post`, which refunds its 100 credits, and schedule the new version after the user approves it. Cancel only rows the user named.
