# Platform requirements

Check a post against its platform before asking the user to approve it. A request that breaks one of these fails with HTTP 400 or with an error for that platform in `results`.

| Platform | Text | Media | Options |
| --- | --- | --- | --- |
| `x` | Up to 280 weighted characters. Korean, Japanese and Chinese characters count as 2, a URL counts as 23 | Up to 4 images | None |
| `instagram` | Caption | At least one image or a video. Up to 10 images | None |
| `threads` | Up to 500 characters | Up to 20 images, or a video | Optional `topic` |
| `youtube` | `content` is the description, up to 5000 UTF-8 bytes, without `<` or `>` | `videoURL` required. The upload is for YouTube Shorts | `youtube` required |
| `tiktok` | `content` is not used. The caption is `tiktok.title` | `videoURL` required, and it must be an address of a video already uploaded to Autoke | `tiktok` required |

Facebook is not available through these tools.

## YouTube options

Every field except the last is required.

| Field | Value |
| --- | --- |
| `title` | 1 to 100 characters, without `<` or `>` |
| `privacyStatus` | `public`, `unlisted` or `private` |
| `madeForKids` | `true` or `false` |
| `containsSyntheticMedia` | `true` or `false`. Whether the video has realistic altered or generated content |
| `notifySubscribers` | Optional. Defaults to `false` |

## TikTok options

Every field is required.

| Field | Value |
| --- | --- |
| `title` | The caption, including hashtags. 1 to 2200 characters |
| `privacyLevel` | `PUBLIC_TO_EVERYONE`, `MUTUAL_FOLLOW_FRIENDS`, `FOLLOWER_OF_CREATOR` or `SELF_ONLY`. The connected account must allow the value |
| `allowComment`, `allowDuet`, `allowStitch` | `true` or `false`. The account's own settings can turn these off |
| `brandOrganic` | `true` when the video promotes the user's own brand |
| `brandContent` | `true` when it is a paid partnership. Cannot be combined with `SELF_ONLY` |
| `isAIGC` | `true` when the video is AI-generated |

A TikTok video from outside Autoke cannot be sent by address. It is sent as a file, as described under Files on this computer in the publish skill, or the user uploads it in the Autoke app.

## The user chooses visibility and disclosures

Visibility (`privacyStatus`, `privacyLevel`), the audience setting (`madeForKids`), and the disclosures (`containsSyntheticMedia`, `brandOrganic`, `brandContent`, `isAIGC`) have legal and platform-policy weight. Ask the user for each one that they have not stated. Never fill them with a default, and never carry a value over from an earlier post without saying so.
